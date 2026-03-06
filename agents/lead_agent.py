from __future__ import annotations

from typing import List

from langchain_core.prompts import PromptTemplate

from backend.models.schemas import Lead
from integrations.apify_client import ApifyMapsClient


class LeadFinderAgent:
    def __init__(self, apify_client: ApifyMapsClient) -> None:
        self.apify_client = apify_client
        self.brief_prompt = PromptTemplate.from_template(
            "Find {limit} businesses in {city} for industry {industry}."
        )

    def run(self, industry: str, city: str, limit: int) -> List[Lead]:
        _ = self.brief_prompt.format(industry=industry, city=city, limit=limit)
        rows = self.apify_client.fetch_businesses(industry=industry, city=city, limit=limit)
        leads = []
        for row in rows:
            leads.append(
                Lead(
                    name=row.get("title") or row.get("name") or "Unknown Business",
                    phone=row.get("phone"),
                    address=row.get("address"),
                    website=row.get("website"),
                    has_reviews=(row.get("reviewsCount") or 0) > 0,
                )
            )
        return leads
