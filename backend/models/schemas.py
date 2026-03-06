from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class Lead(BaseModel):
    name: str
    website: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    has_reviews: bool = False
    size_estimate: Optional[str] = None
    linkedin_url: Optional[str] = None
    instagram_url: Optional[str] = None
    social_gap_signal: Optional[str] = None
    score: int = 0
    outreach_email: Optional[str] = None


class LeadsResponse(BaseModel):
    leads: List[Lead]


class MetricsResponse(BaseModel):
    leads_generated: int
    transactions: int
    revenue: float
    buyers: int
