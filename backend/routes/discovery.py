from __future__ import annotations

import os

from fastapi import APIRouter

router = APIRouter(tags=["discovery"])


@router.get("/.well-known/agent.json")
def agent_card() -> dict:
    public_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
    return {
        "name": os.getenv("AGENT_NAME", "Autonomous Lead Seller"),
        "description": os.getenv("AGENT_DESCRIPTION", "Metered lead generation service with social-growth scoring"),
        "version": "1.0.0",
        "service": {
            "endpoint": f"{public_url}/leads",
            "stream_endpoint": f"{public_url}/leads/stream",
            "pricing": {
                "10_leads": "1_credit",
                "50_leads": "3_credits",
                "100_leads": "5_credits",
            },
            "payment": {
                "scheme": "x402",
                "header": "payment-signature",
            },
        },
        "contact": os.getenv("AGENT_CONTACT", "team@example.com"),
    }
