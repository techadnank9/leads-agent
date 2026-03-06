from __future__ import annotations

from integrations.nevermined_client import NeverminedClient
from integrations.privy_client import PrivyWalletClient


class PaymentService:
    def __init__(self, nevermined: NeverminedClient, privy: PrivyWalletClient) -> None:
        self.nevermined = nevermined
        self.privy = privy

    def charge_for_request(self, buyer_id: str, limit: int, payment_proof: str) -> dict:
        credits = self.nevermined.credits_for_limit(limit)
        self.nevermined.verify_payment_proof(
            payment_proof=payment_proof,
            buyer_id=buyer_id,
            credits_required=credits,
        )
        estimated_cost = credits * 0.23
        if not self.privy.spend(estimated_cost):
            raise RuntimeError("Agent budget exhausted. Spending halted.")
        return self.nevermined.verify_and_burn_credits(buyer_id=buyer_id, requested_leads=limit)
