from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class EconomyStore:
    provider_choices: dict[str, int] = field(default_factory=dict)
    buyer_spend_usd: dict[str, float] = field(default_factory=dict)
    buyer_revenue_usd: dict[str, float] = field(default_factory=dict)

    def record_provider_choice(self, provider: str) -> None:
        self.provider_choices[provider] = self.provider_choices.get(provider, 0) + 1

    def record_buyer_spend(self, buyer_id: str, amount_usd: float) -> None:
        self.buyer_spend_usd[buyer_id] = round(self.buyer_spend_usd.get(buyer_id, 0.0) + amount_usd, 2)

    def record_buyer_revenue(self, buyer_id: str, amount_usd: float) -> None:
        self.buyer_revenue_usd[buyer_id] = round(self.buyer_revenue_usd.get(buyer_id, 0.0) + amount_usd, 2)


economy_store = EconomyStore()
