from __future__ import annotations

from dataclasses import dataclass
from typing import List

import requests

from backend.services.economy import economy_store


@dataclass
class ProviderOption:
    name: str
    endpoint: str
    expected_lead_quality: float
    price_usd: float


class BuyerAgent:
    def __init__(self, budget_usd: float) -> None:
        self.budget_usd = budget_usd

    @staticmethod
    def roi_score(expected_quality: float, price_usd: float) -> float:
        if price_usd <= 0:
            return 0.0
        return expected_quality / price_usd

    def choose_provider(self, providers: List[ProviderOption]) -> ProviderOption:
        affordable = [p for p in providers if p.price_usd <= self.budget_usd]
        if not affordable:
            raise RuntimeError("No affordable providers within budget")
        selected = max(affordable, key=lambda p: self.roi_score(p.expected_lead_quality, p.price_usd))
        economy_store.record_provider_choice(selected.name)
        return selected

    def buy(self, buyer_id: str, providers: List[ProviderOption]) -> dict:
        provider = self.choose_provider(providers)
        response = requests.get(provider.endpoint, timeout=30)
        if response.status_code >= 400:
            raise RuntimeError(f"Provider request failed: {response.status_code} {response.text[:120]}")
        self.budget_usd -= provider.price_usd
        economy_store.record_buyer_spend(buyer_id, provider.price_usd)
        return {
            "provider": provider.name,
            "remaining_budget": round(self.budget_usd, 2),
            "payload": response.json(),
        }
