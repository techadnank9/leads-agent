from __future__ import annotations

from dataclasses import dataclass


@dataclass
class MetricsStore:
    leads_generated: int = 0
    transactions: int = 0
    revenue: float = 0.0
    buyers: set[str] | None = None

    def __post_init__(self) -> None:
        if self.buyers is None:
            self.buyers = set()

    def record_sale(self, buyer_id: str, leads_count: int, transactions: int, revenue: float) -> None:
        self.leads_generated += leads_count
        self.transactions = transactions
        self.revenue = revenue
        self.buyers.add(buyer_id)


metrics_store = MetricsStore()
