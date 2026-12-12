from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CriterionEvaluationSchema(BaseModel):
    criterion: str
    score: float
    max_score: float
    pct: float
    reason: str
    weaknesses: list[str]
    improvements: list[str]


class QualitativeCriterionFeedback(BaseModel):
    criterion: str
    reason: str
    weaknesses: list[str]
    improvements: list[str]


class EvaluationQualitativeSchema(BaseModel):
    summary: str
    criterion_feedback: list[QualitativeCriterionFeedback] = Field(min_length=8, max_length=8)
    strategy_strengths: list[str]
    missing_elements: list[str]
    risk_analysis: list[str]
    improvement_recommendations: list[str]
    priority_action_list: list[str]


class EvaluateRequest(BaseModel):
    business_id: UUID


class OptimizeRequest(BaseModel):
    business_id: UUID
    revision_instructions: str | None = None


class BeforeAfterCriterionDelta(BaseModel):
    criterion: str
    before_score: float
    after_score: float
    max_score: float
    delta: float


class BeforeAfterComparison(BaseModel):
    before_overall_score: float
    after_overall_score: float
    overall_delta: float
    criterion_deltas: list[BeforeAfterCriterionDelta]


class StrategyEvaluationResponse(BaseModel):
    evaluation_id: UUID
    strategy_id: UUID
    business_id: UUID
    business_name: str
    overall_score: float
    disclaimer: str
    summary: str
    criteria: list[CriterionEvaluationSchema]
    strategy_strengths: list[str]
    missing_elements: list[str]
    risk_analysis: list[str]
    improvement_recommendations: list[str]
    priority_action_list: list[str]
    before_after: BeforeAfterComparison | None = None
    evaluated_at: datetime
