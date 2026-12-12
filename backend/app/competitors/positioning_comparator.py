from app.schemas.competitive_intelligence import PositioningComparisonSchema
from app.strategies.context_builder import run_gemini_structured_task


def compare_positioning(
    context_a: dict,
    context_b: dict,
    industry: str,
    target_market: str,
) -> PositioningComparisonSchema:
    """Compare positioning, value prop, USP, pricing, products, messaging, and advantages."""
    payload = {
        "industry": industry,
        "target_market": target_market,
        "business_a": context_a,
        "business_b": context_b,
    }
    instruction = (
        "You are a senior competitive positioning analyst.\n"
        "Compare Business A and Business B across EXACTLY these 6 dimensions in matrix:\n"
        "1. Brand Positioning\n"
        "2. Value Proposition\n"
        "3. Unique Selling Proposition (USP)\n"
        "4. Pricing Differences (state 'Not available' where pricing is not public)\n"
        "5. Product & Service Differentiation\n"
        "6. Brand Messaging\n"
        "Also produce competitive_advantages (business_a_strengths, business_b_strengths, "
        "differentiating_factors, market_positioning_opportunities).\n"
        "Keep verified facts separate from inferences and never fabricate pricing or features."
    )
    result, _ = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=payload,
        response_schema=PositioningComparisonSchema,
        error_code="POSITIONING_COMPARISON_FAILED",
    )
    return result
