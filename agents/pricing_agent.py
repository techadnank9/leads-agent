from __future__ import annotations

from typing import List

from backend.models.schemas import Lead


class PricingAgent:
    def run(self, leads: List[Lead]) -> dict:
        avg_score = sum(l.score for l in leads) / max(len(leads), 1)
        tier = "standard"
        if avg_score >= 80:
            tier = "premium"
        elif avg_score >= 60:
            tier = "plus"
        return {
            "tier": tier,
            "avg_score": round(avg_score, 2),
        }
