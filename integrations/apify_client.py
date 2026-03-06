from __future__ import annotations

import os
import re
import logging
from typing import Any, Dict, List

from apify_client import ApifyClient

logger = logging.getLogger(__name__)


class ApifyMapsClient:
    def __init__(self) -> None:
        self.token = os.getenv("APIFY_API_TOKEN")
        self.actor_id = os.getenv("APIFY_GOOGLE_MAPS_ACTOR_ID", "compass/crawler-google-places")
        if not self.token:
            raise RuntimeError("APIFY_API_TOKEN is required")
        self._client = ApifyClient(self.token)
        self.last_raw_results: List[Dict[str, Any]] = []

    def fetch_businesses(self, industry: str, city: str, limit: int) -> List[Dict[str, Any]]:
        normalized_industry = self._normalize_term(industry)
        normalized_city = self._normalize_city(city)
        run_input = {
            "searchStringsArray": [f"{normalized_industry} in {normalized_city}"],
            "maxCrawledPlacesPerSearch": limit,
            "language": "en",
        }
        run = self._client.actor(self.actor_id).call(run_input=run_input)
        dataset_items = list(self._client.dataset(run["defaultDatasetId"]).iterate_items())
        self.last_raw_results = dataset_items[:limit]
        logger.info("Apify returned %s places for query '%s in %s'", len(dataset_items), normalized_industry, normalized_city)
        for idx, item in enumerate(dataset_items[:5], start=1):
            logger.info("Apify sample %s: %s", idx, item)
        return dataset_items[:limit]

    @staticmethod
    def _normalize_term(value: str) -> str:
        cleaned = re.sub(r"[-_]+", " ", value).strip()
        return re.sub(r"\s+", " ", cleaned)

    @staticmethod
    def _normalize_city(city: str) -> str:
        cleaned = re.sub(r"[-_]+", " ", city).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        lower = cleaned.lower()
        if "san francisco" in lower and "california" not in lower:
            return "San Francisco, California, USA"
        return cleaned
