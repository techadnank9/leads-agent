from __future__ import annotations

import json

from fastapi import APIRouter, Header, HTTPException, Query, Response
from fastapi.responses import JSONResponse, StreamingResponse

from backend.models.schemas import LeadsResponse
from backend.services.container import get_container
from backend.services.economy import economy_store
from backend.services.errors import ProviderStageError
from backend.services.metrics import metrics_store
from backend.services.scoring import LeadScorer

router = APIRouter(tags=["leads"])


@router.get("/leads", response_model=LeadsResponse)
def get_leads(
    industry: str = Query(..., min_length=2),
    city: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=100),
    x_buyer_id: str = Header("anonymous"),
    payment_signature: str = Header("", alias="payment-signature"),
) -> LeadsResponse:
    container = get_container()
    try:
        payment = container.payments.charge_for_request(
            buyer_id=x_buyer_id,
            limit=limit,
            payment_proof=payment_signature,
        )
        leads_response, _pricing_meta = container.ceo.run(industry=industry, city=city, limit=limit)
    except RuntimeError as exc:
        if "missing payment proof" in str(exc).lower():
            return JSONResponse(
                status_code=402,
                content={
                    "error": "payment_required",
                    "message": "Provide x402 payment signature in 'payment-signature' header",
                    "credits_required": container.payments.nevermined.credits_for_limit(limit),
                },
                headers={"payment-required": "x402"},
            )
        if "budget exhausted" in str(exc).lower():
            raise HTTPException(status_code=402, detail=str(exc)) from exc
        raise HTTPException(status_code=503, detail=f"Runtime failure: {exc}") from exc
    except ProviderStageError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Provider failure: {exc}") from exc

    metrics_store.record_sale(
        buyer_id=x_buyer_id,
        leads_count=len(leads_response.leads),
        transactions=payment["transactions"],
        revenue=float(payment["revenue"]),
    )
    economy_store.record_buyer_revenue(x_buyer_id, float(payment["amount_usd"]))
    response = JSONResponse(content=leads_response.model_dump())
    response.headers["payment-response"] = json.dumps(
        {
            "credits_burned": payment["credits_burned"],
            "amount_usd": payment["amount_usd"],
            "buyer_id": x_buyer_id,
        }
    )
    return response


@router.get("/leads/stream")
def stream_leads(
    industry: str = Query(..., min_length=2),
    city: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=100),
    buyer_id: str | None = Query(None),
    payment_signature: str | None = Query(None),
    x_buyer_id: str = Header("anonymous"),
) -> StreamingResponse:
    container = get_container()
    effective_buyer = buyer_id or x_buyer_id
    effective_payment_proof = payment_signature or ""

    def event(payload: dict) -> str:
        return f"data: {json.dumps(payload)}\n\n"

    def generate():
        try:
            yield event({"stage": "payment", "status": "started"})
            payment = container.payments.charge_for_request(
                buyer_id=effective_buyer,
                limit=limit,
                payment_proof=effective_payment_proof,
            )
            yield event(
                {
                    "stage": "payment",
                    "status": "completed",
                    "credits_burned": payment["credits_burned"],
                    "buyer_id": effective_buyer,
                }
            )

            yield event({"stage": "lead_finder", "status": "started"})
            leads = container.finder.run(industry=industry, city=city, limit=limit)
            yield event(
                {
                    "stage": "lead_finder",
                    "status": "completed",
                    "count": len(leads),
                    "leads": [lead.model_dump() for lead in leads[:3]],
                    "raw_apify": container.apify.last_raw_results,
                }
            )

            yield event({"stage": "lead_enrichment", "status": "started"})
            leads = container.enrichment.run(leads=leads, city=city)
            yield event(
                {
                    "stage": "lead_enrichment",
                    "status": "completed",
                    "count": len(leads),
                    "leads": [lead.model_dump() for lead in leads[:3]],
                }
            )

            yield event({"stage": "outreach", "status": "started"})
            leads = container.outreach.run(leads=leads, industry=industry)
            yield event({"stage": "outreach", "status": "completed", "count": len(leads)})

            yield event({"stage": "scoring", "status": "started"})
            for lead in leads:
                lead.score = LeadScorer.score(lead)
            yield event({"stage": "scoring", "status": "completed"})

            _pricing_meta = container.pricing.run(leads)
            sellable = container.sales.run(leads)
            response = LeadsResponse(leads=sellable)

            metrics_store.record_sale(
                buyer_id=effective_buyer,
                leads_count=len(response.leads),
                transactions=payment["transactions"],
                revenue=float(payment["revenue"]),
            )
            economy_store.record_buyer_revenue(effective_buyer, float(payment["amount_usd"]))

            yield event({"stage": "completed", "status": "completed", "leads": response.model_dump()["leads"]})
        except Exception as exc:
            yield event({"stage": "failed", "status": "failed", "detail": str(exc)})

    return StreamingResponse(generate(), media_type="text/event-stream")
