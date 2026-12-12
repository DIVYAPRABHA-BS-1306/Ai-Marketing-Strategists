from uuid import UUID

from pydantic import BaseModel, Field


class KeywordRecommendationSchema(BaseModel):
    keyword: str
    keyword_type: str  # Primary | Secondary | Long-tail | Local SEO | Commercial | Informational | Transactional
    search_intent: str  # Informational | Commercial | Transactional | Navigational
    funnel_stage: str  # TOFU | MOFU | BOFU
    relevance_score: int = Field(ge=1, le=100)
    competition_assessment: str
    estimated_volume_band: str = "Unavailable (No SEO provider connected)"
    estimated_difficulty: int = Field(default=50, ge=1, le=100)
    priority_score: int = Field(ge=1, le=100)
    business_relevance: str
    suggested_landing_page: str


class KeywordResearchBundleSchema(BaseModel):
    keywords: list[KeywordRecommendationSchema] = Field(min_length=10, max_length=25)


class SeoContentGapSchema(BaseModel):
    competitor_covered_topics: list[str]
    missing_landing_pages: list[str]
    missing_educational_articles: list[str]
    long_tail_opportunities: list[str]
    local_search_opportunities: list[str]


class ContentTopicSuggestionSchema(BaseModel):
    blog_title: str
    target_keyword: str
    article_outline: list[str]
    seo_headings: list[str]
    meta_title: str
    meta_description: str
    suggested_url: str


class SeoActionItemSchema(BaseModel):
    category: str  # On-page SEO | Technical SEO | Content SEO | Local SEO | Internal linking
    priority: str  # P0 Critical | P1 High | P2 Medium
    recommendation: str
    evidence_source: str
    expected_impact: str


class SeoStrategySynthesisSchema(BaseModel):
    content_topics: list[ContentTopicSuggestionSchema] = Field(min_length=3, max_length=8)
    action_plan: list[SeoActionItemSchema] = Field(min_length=5, max_length=12)


class SeoAnalyzeRequest(BaseModel):
    business_id: UUID


class SeoIntelligenceResponse(BaseModel):
    business_id: UUID
    business_name: str
    metrics_source: str  # ai_estimated | live_seo_provider
    metrics_disclaimer: str
    keywords: list[KeywordRecommendationSchema]
    content_gaps: SeoContentGapSchema
    content_topics: list[ContentTopicSuggestionSchema]
    action_plan: list[SeoActionItemSchema]
