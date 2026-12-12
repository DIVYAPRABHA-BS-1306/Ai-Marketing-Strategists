from uuid import UUID

from pydantic import BaseModel, Field


class CampaignPlanRequest(BaseModel):
    business_id: UUID
    selected_objectives: list[str] = Field(..., min_length=1)
    total_budget: float = Field(..., gt=0)
    duration_days: int = Field(default=30, ge=7, le=365)
    target_geography: str = Field(default="North America", min_length=2)
    currency: str = Field(default="USD", min_length=3, max_length=10)
    custom_platform_weights: dict[str, float] | None = None


class PlannedCampaignSchema(BaseModel):
    campaign_name: str
    objective: str
    target_audience: str
    audience_segment: str
    platform: str  # Instagram | Facebook | LinkedIn | Google
    campaign_message: str
    creative_concept: str
    cta: str
    duration_days: int
    recommended_budget: float
    funnel_stage: str = "MOFU"
    timeline_phase: str = "Weeks 1-4"
    success_kpis: list[str]


class PlatformBudgetAllocationSchema(BaseModel):
    platform: str
    share_pct: float
    allocated_budget: float
    daily_spend_estimate: float
    allocation_rationale: str


class BudgetScenarioSchema(BaseModel):
    tier: str  # Low | Medium | High
    total_budget: float
    daily_spend_estimate: float
    recommended_focus: str
    directional_kpi_outlook: str


class CampaignTimelinePhaseSchema(BaseModel):
    phase: str
    focus: str
    key_actions: list[str]


class KpiFrameworkItemSchema(BaseModel):
    funnel_stage: str
    primary_metrics: list[str]
    measurement_note: str


class PlatformShareHint(BaseModel):
    platform: str  # Instagram | Facebook | LinkedIn | Google
    share_pct: float
    rationale: str


class CampaignAISynthesisSchema(BaseModel):
    campaigns: list[PlannedCampaignSchema] = Field(min_length=4, max_length=8)
    platform_allocations: list[PlatformShareHint] = Field(min_length=4, max_length=4)
    campaign_timeline: list[CampaignTimelinePhaseSchema] = Field(min_length=3, max_length=5)
    expected_kpi_framework: list[KpiFrameworkItemSchema] = Field(min_length=3, max_length=4)
    allocation_assumptions: list[str]


class CampaignPlanResponse(BaseModel):
    business_id: UUID
    business_name: str
    total_budget: float
    duration_days: int
    target_geography: str
    currency: str
    disclaimer: str
    campaigns: list[PlannedCampaignSchema]
    budget_allocations: list[PlatformBudgetAllocationSchema]
    budget_scenarios: list[BudgetScenarioSchema]
    campaign_timeline: list[CampaignTimelinePhaseSchema]
    expected_kpi_framework: list[KpiFrameworkItemSchema]
    allocation_assumptions: list[str]
