from __future__ import annotations


class ProviderStageError(Exception):
    def __init__(self, stage: str, original: Exception) -> None:
        self.stage = stage
        self.original = original
        super().__init__(f"{stage} failed: {original}")
