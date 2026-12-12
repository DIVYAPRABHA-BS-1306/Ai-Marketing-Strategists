from pydantic import BaseModel

from app.models.marketing_strategy import MarketingStrategy
from app.schemas.strategies import BrandIntelligenceSchema, MultiPlatformStrategySchema
from app.strategies.context_builder import run_gemini_structured_task


class StrategyRevisionSchema(BaseModel):
    brand_intelligence: BrandIntelligenceSchema
    platform_strategies: MultiPlatformStrategySchema | None = None
    revision_summary: str


def optimize_strategy_from_evaluation(
    grounding_context: dict,
    strategy: MarketingStrategy,
    weak_criteria_notes: list[str],
    user_instructions: str | None = None,
) -> tuple[StrategyRevisionSchema, str]:
    """Revise low-scoring strategy sections using Gemini based on evaluation feedback."""
    pos_json = strategy.brand_positioning_json or {}
    enriched = {
        **grounding_context,
        "current_brand_intelligence": pos_json.get("brand_intelligence", {}),
        "current_platform_strategies": strategy.platform_strategies_json or {},
        "low_scoring_criteria_and_gaps": weak_criteria_notes,
        "user_revision_instructions": user_instructions or "Strengthen weak rubric areas and evidence alignment.",
    }

    instruction = (
        "You are a Chief Marketing Strategist revising an existing marketing strategy.\n"
        "Address the low_scoring_criteria_and_gaps and user_revision_instructions.\n"
        "Strengthen brand_positioning, unique_selling_proposition, differentiation_strategy, "
        "evidence_citations, and platform_strategies (if provided) with concrete evidence."
    )

    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=enriched,
        response_schema=StrategyRevisionSchema,
        error_code="STRATEGY_OPTIMIZATION_FAILED",
    )
