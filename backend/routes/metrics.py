from __future__ import annotations

from fastapi import APIRouter

from backend.models.schemas import MetricsResponse
from backend.services.metrics import metrics_store

router = APIRouter(tags=["metrics"])


@router.get("/metrics", response_model=MetricsResponse)
def get_metrics() -> MetricsResponse:
    return MetricsResponse(
        leads_generated=metrics_store.leads_generated,
        transactions=metrics_store.transactions,
        revenue=metrics_store.revenue,
        buyers=len(metrics_store.buyers or set()),
    )
