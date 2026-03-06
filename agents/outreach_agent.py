from __future__ import annotations

from typing import List

from langchain_core.prompts import PromptTemplate

from backend.models.schemas import Lead


class OutreachAgent:
    def __init__(self) -> None:
        self.email_prompt = PromptTemplate.from_template(
            "Write a concise cold email to {company} in {industry} offering social media growth."
        )

    def run(self, leads: List[Lead], industry: str) -> List[Lead]:
        for lead in leads:
            _ = self.email_prompt.format(company=lead.name, industry=industry)
            social_hook = lead.social_gap_signal or "We identified room to improve social visibility."
            lead.outreach_email = (
                f"Hi {lead.name} team,\n\n"
                f"We help {industry} companies grow inbound demand through short-form content, creator-style ads, and weekly social optimization.\n"
                f"Quick signal from our scan: {social_hook}. "
                "If useful, we can share a free 14-day social growth plan tailored to your market.\n\n"
                "Open to a 15-minute walkthrough next week?\n\nBest,\nAutonomous Growth Team"
            )
        return leads
