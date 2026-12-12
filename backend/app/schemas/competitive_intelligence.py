from typing import Literal

from pydantic import BaseModel, Field


class DualCompareRequest(BaseModel):
    business_a_url: str = Field(..., min_length=4, max_length=500)
    business_b_url: str = Field(..., min_length=4, max_length=500)
    industry: str = Field(..., min_length=2, max_length=120)
    target_market: str = Field(default="Global", min_length=2, max_length=120)


class VerifiedBusinessProfile(BaseModel):
    source_url: str
    page_title: str
    meta_description: str
    pricing_info: str
    ctas: list[str]
    headings_sample: list[str]
    extraction_method: str


class AnalyzedBusinessSummary(BaseModel):
    label: str  # Business A | Business B
    business_name: str
    industry: str
    value_proposition: str
    brand_positioning: str
    usps: list[str]
    products_and_services: list[str]
    verified_facts: VerifiedBusinessProfile


class PositioningRow(BaseModel):
    dimension: str
    business_a: str
    business_b: str
    key_difference: str


class CompetitiveAdvantagesSchema(BaseModel):
    business_a_strengths: list[str]
    business_b_strengths: list[str]
    differentiating_factors: list[str]
    market_positioning_opportunities: list[str]


class PositioningComparisonSchema(BaseModel):
    matrix: list[PositioningRow] = Field(min_length=6, max_length=6)
    competitive_advantages: CompetitiveAdvantagesSchema


class ContentGapComparisonSchema(BaseModel):
    business_a_themes: list[str]
    business_b_themes: list[str]
    shared_topics: list[str]
    missing_topics: list[str]
    untapped_content_opportunities: list[str]
    platform_specific_differences: list[str]


class SeoGapComparisonSchema(BaseModel):
    shared_keyword_opportunities: list[str]
    unique_keyword_themes: list[str]
    missing_keyword_clusters: list[str]
    search_intent_opportunities: list[str]
    missing_landing_pages: list[str]
    content_topic_opportunities: list[str]


class UntappedOpportunitySchema(BaseModel):
    title: str
    description: str
    why_neither_addresses: str
    recommended_angle: str


class CompetitiveGapBundleSchema(BaseModel):
    content_gaps: ContentGapComparisonSchema
    seo_gaps: SeoGapComparisonSchema
    untapped_opportunities: list[UntappedOpportunitySchema] = Field(min_length=3, max_length=6)


class AudienceOverlapSchema(BaseModel):
    hypothesis_disclaimer: str = (
        "AI-generated hypothesis based on public website positioning; validate with actual customer research."
    )
    shared_audience_segments: list[str]
    business_a_unique_segments: list[str]
    business_b_unique_segments: list[str]
    different_pain_points: list[str]
    different_purchasing_motivations: list[str]
    underserved_audiences: list[str]
    business_a_unique_pct: int = Field(ge=10, le=70)
    shared_pct: int = Field(ge=10, le=70)
    business_b_unique_pct: int = Field(ge=10, le=70)


class DualCompareResponse(BaseModel):
    industry: str
    target_market: str
    business_a: AnalyzedBusinessSummary
    business_b: AnalyzedBusinessSummary
    positioning_comparison: PositioningComparisonSchema
    content_gaps: ContentGapComparisonSchema
    seo_gaps: SeoGapComparisonSchema
    audience_overlap: AudienceOverlapSchema
    untapped_opportunities: list[UntappedOpportunitySchema]


class DifferentiatedStrategyRequest(BaseModel):
    selected_business: Literal["business_a", "business_b"] = "business_a"
    comparison_context: DualCompareResponse


class DifferentiatedCampaignIdea(BaseModel):
    campaign_name: str
    platform: str
    target_segment: str
    core_angle: str
    cta: str


class DifferentiatedStrategySchema(BaseModel):
    target_business_name: str
    unique_positioning: str
    underserved_segments_targeted: list[str]
    original_content_themes: list[str]
    new_seo_opportunities: list[str]
    differentiated_campaigns: list[DifferentiatedCampaignIdea]
    actionable_recommendations: list[str]
    originality_note: str = "Original strategy tailored to verified positioning gaps without copying competitor content."
