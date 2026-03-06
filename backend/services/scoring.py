from __future__ import annotations

from backend.models.schemas import Lead


class LeadScorer:
    @staticmethod
    def score(lead: Lead) -> int:
        score = 0
        if lead.email:
            score += 20
        if lead.phone:
            score += 20
        if lead.website:
            score += 20
        if lead.has_reviews:
            score += 20
        if lead.size_estimate:
            score += 20
        return score
