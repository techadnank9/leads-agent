from __future__ import annotations

from agents.enrichment_agent import LeadEnrichmentAgent
from agents.lead_agent import LeadFinderAgent
from agents.outreach_agent import OutreachAgent
from agents.pricing_agent import PricingAgent
from agents.sales_agent import SalesAgent
from backend.models.schemas import LeadsResponse
from backend.services.errors import ProviderStageError
from backend.services.scoring import LeadScorer


class CEOAgent:
    def __init__(
        self,
        finder: LeadFinderAgent,
        enrichment: LeadEnrichmentAgent,
        outreach: OutreachAgent,
        pricing: PricingAgent,
        sales: SalesAgent,
    ) -> None:
        self.finder = finder
        self.enrichment = enrichment
        self.outreach = outreach
        self.pricing = pricing
        self.sales = sales

    def run(self, industry: str, city: str, limit: int) -> tuple[LeadsResponse, dict]:
        try:
            leads = self.finder.run(industry=industry, city=city, limit=limit)
        except Exception as exc:
            raise ProviderStageError("lead_finder", exc) from exc

        try:
            leads = self.enrichment.run(leads=leads, city=city)
        except Exception as exc:
            raise ProviderStageError("lead_enrichment", exc) from exc

        try:
            leads = self.outreach.run(leads=leads, industry=industry)
        except Exception as exc:
            raise ProviderStageError("outreach", exc) from exc

        for lead in leads:
            lead.score = LeadScorer.score(lead)

        try:
            pricing_meta = self.pricing.run(leads)
        except Exception as exc:
            raise ProviderStageError("pricing", exc) from exc

        try:
            sellable = self.sales.run(leads)
        except Exception as exc:
            raise ProviderStageError("sales", exc) from exc

        return LeadsResponse(leads=sellable), pricing_meta
