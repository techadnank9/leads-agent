from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from agents.buyer_agent import BuyerAgent, ProviderOption
from backend.services.economy import economy_store

router = APIRouter(tags=["economy"])


class ProviderIn(BaseModel):
    name: str
    endpoint: str
    expected_lead_quality: float
    price_usd: float


class BuyRequest(BaseModel):
    buyer_id: str
    budget_usd: float
    providers: list[ProviderIn]


@router.get("/economy/status")
def economy_status() -> dict:
    return {
        "provider_choices": economy_store.provider_choices,
        "buyer_spend_usd": economy_store.buyer_spend_usd,
        "buyer_revenue_usd": economy_store.buyer_revenue_usd,
    }


@router.post("/buyer/run")
def run_buyer(req: BuyRequest) -> dict:
    if not req.providers:
        raise HTTPException(status_code=400, detail="providers cannot be empty")

    agent = BuyerAgent(budget_usd=req.budget_usd)
    providers = [ProviderOption(**p.model_dump()) for p in req.providers]
    try:
        return agent.buy(req.buyer_id, providers)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
