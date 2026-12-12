from app.schemas.competitive_intelligence import (
    DifferentiatedStrategySchema,
    DualCompareResponse,
)
from app.strategies.context_builder import run_gemini_structured_task


def generate_differentiated_strategy(
    selected_business: str,
    comparison: DualCompareResponse,
) -> DifferentiatedStrategySchema:
    """Generate an original differentiated marketing strategy for Business A or Business B."""
    target = comparison.business_a if selected_business == "business_a" else comparison.business_b
    rival = comparison.business_b if selected_business == "business_a" else comparison.business_a

    payload = {
        "target_business": target.model_dump(),
        "rival_business": rival.model_dump(),
        "positioning_comparison": comparison.positioning_comparison.model_dump(),
        "content_gaps": comparison.content_gaps.model_dump(),
        "seo_gaps": comparison.seo_gaps.model_dump(),
        "audience_overlap": comparison.audience_overlap.model_dump(),
        "untapped_opportunities": [o.model_dump() for o in comparison.untapped_opportunities],
    }

    instruction = (
        f"You are a Chief Marketing Strategist crafting an ORIGINAL differentiated strategy for {target.business_name}.\n"
        "REQUIREMENTS:\n"
        "- Highlight unique_positioning that clearly separates it from the rival.\n"
        "- Target underserved_segments_targeted.\n"
        "- Recommend original_content_themes (never copy competitor content).\n"
        "- Recommend new_seo_opportunities, differentiated_campaigns, and actionable_recommendations."
    )

    result, _ = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=payload,
        response_schema=DifferentiatedStrategySchema,
        error_code="DIFFERENTIATED_STRATEGY_FAILED",
    )
    return result
