from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class BrandIntelligenceSchema(BaseModel):
    brand_positioning: str
    unique_selling_proposition: str
    core_value_proposition: str
    brand_personality: list[str]
    brand_messaging: str
    differentiation_strategy: str
    evidence_citations: list[str] = Field(default_factory=list)


class SwotItemSchema(BaseModel):
    point: str
    evidence_source: str
    strategic_implication: str


class SwotAnalysisSchema(BaseModel):
    strengths: list[SwotItemSchema]
    weaknesses: list[SwotItemSchema]
    opportunities: list[SwotItemSchema]
    threats: list[SwotItemSchema]


class GapItemSchema(BaseModel):
    gap: str
    evidence_source: str
    recommended_fix: str


class MarketingGapAnalysisSchema(BaseModel):
    missing_marketing_channels: list[GapItemSchema]
    weak_brand_messaging: list[GapItemSchema]
    content_gaps: list[GapItemSchema]
    seo_gaps: list[GapItemSchema]
    audience_engagement_opportunities: list[GapItemSchema]
    conversion_improvement_opportunities: list[GapItemSchema]


class CustomerPersonaSchema(BaseModel):
    persona_name: str
    age_range: str
    occupation: str
    location: str
    demographics: str
    interests: list[str]
    pain_points: list[str]
    needs: list[str]
    buying_motivations: list[str]
    online_behaviour: list[str]
    preferred_platforms: list[str]
    purchase_decision_factors: list[str]
    suitable_marketing_messages: list[str]
    hypothesis_note: str = "AI-generated hypothesis based on website and competitor signals; validate with customer research."


class PersonaListSchema(BaseModel):
    personas: list[CustomerPersonaSchema] = Field(min_length=3, max_length=5)


class MarketingOpportunitySchema(BaseModel):
    opportunity_title: str
    description: str
    business_impact_score: int = Field(ge=1, le=100)
    business_impact: str
    estimated_effort_score: int = Field(ge=1, le=100)
    estimated_effort: str
    priority: str
    reasoning: str
    recommended_next_action: str
    evidence_source: str


class OpportunityListSchema(BaseModel):
    opportunities: list[MarketingOpportunitySchema] = Field(min_length=3, max_length=8)


class PlatformCommonFields(BaseModel):
    platform: str
    priority_share_pct: int = Field(ge=5, le=70)
    objective: str
    target_persona: str
    recommended_content_formats: list[str]
    messaging_direction: str
    campaign_ideas: list[str]
    cta: str
    suggested_posting_frequency: str
    kpis: list[str]
    reasoning: str


class InstagramStrategySchema(PlatformCommonFields):
    marketing_objectives: list[str]
    target_audience: str
    content_pillars: list[str]
    reels_strategy: str
    carousel_strategy: str
    stories_strategy: str
    engagement_strategy: str
    hashtag_suggestions: list[str]
    cta_recommendations: list[str]


class FacebookStrategySchema(PlatformCommonFields):
    marketing_objectives: list[str]
    audience_segments: list[str]
    community_building_strategy: str
    post_strategy: str
    video_strategy: str
    facebook_ads_recommendations: list[str]
    lead_generation_strategy: str


class LinkedInStrategySchema(PlatformCommonFields):
    b2b_audience_strategy: str
    thought_leadership_topics: list[str]
    professional_content_pillars: list[str]
    company_page_strategy: str
    lead_generation_strategy: str
    employer_branding_opportunities: list[str]


class GoogleStrategySchema(PlatformCommonFields):
    google_search_ads_strategy: str
    search_intent_targeting: list[str]
    google_business_profile_recommendations: str
    search_campaign_themes: list[str]
    landing_page_recommendations: list[str]
    conversion_focused_keyword_groups: list[str]


class MultiPlatformStrategySchema(BaseModel):
    instagram: InstagramStrategySchema
    facebook: FacebookStrategySchema
    linkedin: LinkedInStrategySchema
    google: GoogleStrategySchema


class StrategyGenerateRequest(BaseModel):
    business_id: UUID


class StrategyBundleResponse(BaseModel):
    strategy_id: UUID
    business_id: UUID
    business_name: str
    version: int
    status: str
    model_name: str | None
    brand_intelligence: BrandIntelligenceSchema
    swot_analysis: SwotAnalysisSchema
    marketing_gaps: MarketingGapAnalysisSchema
    personas: list[CustomerPersonaSchema]
    opportunities: list[MarketingOpportunitySchema]
    platform_strategies: MultiPlatformStrategySchema | None = None
    created_at: datetime
