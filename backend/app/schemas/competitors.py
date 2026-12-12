from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CompetitorDiscoverRequest(BaseModel):
    business_id: UUID
    max_results: int = Field(default=5, ge=1, le=10)


class DiscoveredCompetitorResponse(BaseModel):
    name: str
    website_url: str
    competitor_type: str
    snippet: str
    search_query: str


class CompetitorDiscoverResponse(BaseModel):
    business_id: UUID
    candidates: list[DiscoveredCompetitorResponse]


class CompetitorAnalyzeRequest(BaseModel):
    business_id: UUID
    competitor_urls: list[str] = Field(..., min_length=1, max_length=6)


class CompetitorRecordResponse(BaseModel):
    id: UUID
    business_id: UUID
    name: str
    website_url: str
    positioning: str
    strengths: list[str]
    weaknesses: list[str]
    differentiation_gap: str
    threat_score: int
    crawl_status: str
    data_provenance: str
    verified_facts: dict
    ai_inference: dict
    created_at: datetime


class CompetitorCompareRequest(BaseModel):
    business_id: UUID


class CompetitorCompareResponse(BaseModel):
    business_id: str
    business_name: str
    competitor_count: int
    positioning_chart: list[dict]
    comparison_matrix: list[dict]
    marketing_gap_summary: list[str]
    seo_opportunity_summary: list[str]
