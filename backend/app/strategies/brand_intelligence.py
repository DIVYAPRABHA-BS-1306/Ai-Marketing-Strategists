from app.schemas.strategies import BrandIntelligenceSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_brand_intelligence(grounding_context: dict) -> tuple[BrandIntelligenceSchema, str]:
    """Synthesize Brand Intelligence grounded in website and competitor evidence."""
    instruction = (
        "You are a Chief Brand Strategist.\n"
        "Generate Brand Intelligence for the primary business:\n"
        "- brand_positioning\n"
        "- unique_selling_proposition\n"
        "- core_value_proposition\n"
        "- brand_personality (3-5 traits)\n"
        "- brand_messaging\n"
        "- differentiation_strategy (explicitly contrasting against the analyzed competitors)\n"
        "- evidence_citations (list of concrete facts/URLs from the grounding data supporting this strategy)."
    )
    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=BrandIntelligenceSchema,
        error_code="BRAND_INTELLIGENCE_FAILED",
    )
