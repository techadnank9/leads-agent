from __future__ import annotations

import os
import re
from typing import Dict, Optional

from exa_py import Exa


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}")


class ExaSearchClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("EXA_API_KEY")
        if not self.api_key:
            raise RuntimeError("EXA_API_KEY is required")
        self._client = Exa(api_key=self.api_key)

    def enrich_company(self, company_name: str, city: str) -> Dict[str, Optional[str]]:
        query = (
            f"{company_name} {city} official website contact email "
            "linkedin instagram social media"
        )
        results = self._client.search_and_contents(query, num_results=3)
        website = None
        email = None
        linkedin_url = None
        instagram_url = None

        for item in getattr(results, "results", []):
            url = getattr(item, "url", None)
            if not website and url:
                website = url
            if url and "linkedin.com" in url and not linkedin_url:
                linkedin_url = url
            if url and "instagram.com" in url and not instagram_url:
                instagram_url = url
            text = getattr(item, "text", "") or ""
            if not email:
                m = EMAIL_RE.search(text)
                if m:
                    email = m.group(0)

        social_gap_signal = None
        if not linkedin_url and not instagram_url:
            social_gap_signal = "No strong social profile found"
        elif linkedin_url and not instagram_url:
            social_gap_signal = "LinkedIn present, Instagram unclear"
        elif instagram_url and not linkedin_url:
            social_gap_signal = "Instagram present, LinkedIn unclear"
        else:
            social_gap_signal = "Both LinkedIn and Instagram found"

        return {
            "website": website,
            "email": email,
            "size_estimate": None,
            "linkedin_url": linkedin_url,
            "instagram_url": instagram_url,
            "social_gap_signal": social_gap_signal,
        }
