from __future__ import annotations

from typing import List

from langchain_core.prompts import PromptTemplate

from backend.models.schemas import Lead
from integrations.exa_client import ExaSearchClient


class LeadEnrichmentAgent:
    def __init__(self, exa_client: ExaSearchClient) -> None:
        self.exa_client = exa_client
        self.enrich_prompt = PromptTemplate.from_template(
            "Enrich lead {company} in {city} with website, email, size estimate, and social profiles."
        )

    def run(self, leads: List[Lead], city: str) -> List[Lead]:
        for lead in leads:
            _ = self.enrich_prompt.format(company=lead.name, city=city)
            details = self.exa_client.enrich_company(company_name=lead.name, city=city)
            if not lead.website:
                lead.website = details.get("website")
            if details.get("email"):
                lead.email = details["email"]
            if details.get("size_estimate"):
                lead.size_estimate = details["size_estimate"]
            if details.get("linkedin_url"):
                lead.linkedin_url = details["linkedin_url"]
            if details.get("instagram_url"):
                lead.instagram_url = details["instagram_url"]
            if details.get("social_gap_signal"):
                lead.social_gap_signal = details["social_gap_signal"]
        return leads
