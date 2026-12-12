from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class BusinessAnalyzeRequest(BaseModel):
    website_url: str = Field(..., min_length=4, max_length=500, description="Publicly accessible business website URL")
    business_name: str | None = Field(default=None, max_length=160)
    industry: str | None = Field(default=None, max_length=120)
    target_region: str | None = Field(default=None, max_length=120)
    monthly_budget: float | None = Field(default=None, ge=0)
    primary_goal: str | None = None


class ExtractedSourcePage(BaseModel):
    url: str
    page_type: str
    extraction_method: str
    title: str
    meta_description: str
    headings: list[str]
    ctas: list[str]
    word_count: int


class WebsiteAIAnalysisPayload(BaseModel):
    business_name: str
    industry: str
    business_category: str
    products_and_services: list[str]
    target_market: str
    likely_customer_segments: list[str]
    brand_positioning: str
    unique_selling_propositions: list[str]
    brand_tone_and_messaging: str
    value_proposition: str
    existing_marketing_strengths: list[str]
    potential_marketing_weaknesses: list[str]
    website_conversion_gaps: list[str]


class BusinessResponse(BaseModel):
    id: UUID
    name: str
    website_url: str
    industry: str
    target_region: str
    monthly_budget: float
    currency: str
    primary_goal: str
    is_demo: bool
    created_at: datetime
    updated_at: datetime


class WebsiteAnalysisResponse(BaseModel):
    id: UUID
    business_id: UUID
    url: str
    status: str
    extraction_method: str
    page_title: str | None
    meta_description: str | None
    contact_info: str
    pricing_info: str
    headings: list[str]
    ctas: list[str]
    internal_links: list[dict[str, str]]
    source_pages: list[ExtractedSourcePage]
    ai_analysis: WebsiteAIAnalysisPayload | None
    model_name: str | None = None
    data_provenance: str
    analyzed_at: datetime


class BusinessAnalyzeResponse(BaseModel):
    business: BusinessResponse
    analysis: WebsiteAnalysisResponse
