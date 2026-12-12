from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


ContentStatus = Literal["draft", "approved", "published"]


class GeneratedCalendarEntrySchema(BaseModel):
    day_number: int = Field(ge=1, le=30)
    platform: str
    content_pillar: str
    content_theme: str
    content_format: str
    post_title: str
    caption: str
    relevant_hashtags: list[str]
    cta: str
    target_persona: str
    marketing_objective: str
    suggested_visual_concept: str
    funnel_stage: str = "TOFU"


class GeneratedCalendarBundleSchema(BaseModel):
    items: list[GeneratedCalendarEntrySchema] = Field(min_length=1, max_length=35)


class ContentQualityReport(BaseModel):
    is_valid: bool
    total_items: int
    unique_topics_count: int
    platform_distribution: dict[str, int]
    warnings: list[str]


class ContentGenerateRequest(BaseModel):
    business_id: UUID


class ContentItemCreateRequest(BaseModel):
    business_id: UUID
    day_number: int = Field(ge=1, le=31)
    scheduled_date: str | None = None
    platform: str
    content_pillar: str
    content_theme: str
    content_format: str
    post_title: str
    caption: str
    relevant_hashtags: list[str] = Field(default_factory=list)
    cta: str
    target_persona: str
    marketing_objective: str
    suggested_visual_concept: str
    funnel_stage: str = "TOFU"


class ContentItemUpdateRequest(BaseModel):
    post_title: str | None = None
    caption: str | None = None
    cta: str | None = None
    relevant_hashtags: list[str] | None = None
    suggested_visual_concept: str | None = None
    content_format: str | None = None
    status: ContentStatus | None = None


class ContentItemResponse(BaseModel):
    id: UUID
    strategy_id: UUID
    day_number: int
    scheduled_date: str | None
    platform: str
    content_pillar: str
    content_theme: str
    content_format: str
    post_title: str
    caption: str
    relevant_hashtags: list[str]
    cta: str
    target_persona: str
    marketing_objective: str
    suggested_visual_concept: str
    funnel_stage: str
    status: str
    data_provenance: str


class ContentGenerateResponse(BaseModel):
    business_id: UUID
    strategy_id: UUID
    items: list[ContentItemResponse]
    quality_report: ContentQualityReport
