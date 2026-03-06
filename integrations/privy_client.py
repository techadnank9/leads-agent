from __future__ import annotations

import os
from typing import Dict


class PrivyWalletClient:
    def __init__(self) -> None:
        self.app_id = os.getenv("PRIVY_APP_ID")
        self.secret = os.getenv("PRIVY_APP_SECRET")
        if not self.app_id or not self.secret:
            raise RuntimeError("PRIVY_APP_ID and PRIVY_APP_SECRET are required")
        self.wallet_id = os.getenv("PRIVY_AGENT_WALLET_ID", "agent-wallet-local")
        self.max_budget = float(os.getenv("AGENT_BUDGET_USD", "25.0"))
        self.spent = 0.0

    def create_or_get_agent_wallet(self) -> Dict[str, str]:
        return {
            "wallet_id": self.wallet_id,
            "provider": "privy",
        }

    def can_spend(self, amount_usd: float) -> bool:
        return (self.spent + amount_usd) <= self.max_budget

    def spend(self, amount_usd: float) -> bool:
        if not self.can_spend(amount_usd):
            return False
        self.spent += amount_usd
        return True
