from __future__ import annotations

from typing import List

from backend.models.schemas import Lead


class SalesAgent:
    def run(self, leads: List[Lead]) -> List[Lead]:
        return leads
