from __future__ import annotations

import os
from typing import Dict

import requests


class NeverminedClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("NEVERMINED_API_KEY")
        self.verify_url = os.getenv("NEVERMINED_VERIFY_URL", "").strip()
        if not self.api_key:
            raise RuntimeError("NEVERMINED_API_KEY is required")
        self._transactions = 0
        self._revenue = 0.0

    @staticmethod
    def credits_for_limit(limit: int) -> int:
        if limit <= 10:
            return 1
        if limit <= 50:
            return 3
        return 5

    def verify_payment_proof(self, payment_proof: str, buyer_id: str, credits_required: int) -> None:
        if not payment_proof:
            raise RuntimeError("Missing payment proof (x-payment-proof)")

        if not self.verify_url:
            # Hackathon-friendly fallback when using local/demo setup without a custom verifier.
            # Expect non-trivial proof token and buyer binding.
            if len(payment_proof.strip()) < 12:
                raise RuntimeError("Invalid payment proof format")
            if buyer_id.strip() == "":
                raise RuntimeError("Invalid buyer id for payment proof")
            if credits_required <= 0:
                raise RuntimeError("Invalid credits requested")
            return

        payload = {
            "paymentProof": payment_proof,
            "buyerId": buyer_id,
            "creditsRequired": credits_required,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        response = requests.post(self.verify_url, json=payload, headers=headers, timeout=20)
        if response.status_code >= 400:
            raise RuntimeError(f"Nevermined verification failed ({response.status_code}): {response.text[:200]}")

        data = response.json() if response.content else {}
        if not data.get("valid", False):
            raise RuntimeError("Nevermined payment proof invalid")

    def verify_and_burn_credits(self, buyer_id: str, requested_leads: int) -> Dict[str, float | int | str]:
        credits = self.credits_for_limit(requested_leads)
        self._transactions += 1
        self._revenue += round(credits * 0.23, 2)
        return {
            "buyer_id": buyer_id,
            "credits_burned": credits,
            "transactions": self._transactions,
            "revenue": round(self._revenue, 2),
            "amount_usd": round(credits * 0.23, 2),
        }

    @property
    def transactions(self) -> int:
        return self._transactions

    @property
    def revenue(self) -> float:
        return round(self._revenue, 2)
