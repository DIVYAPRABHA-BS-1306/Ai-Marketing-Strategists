from app.schemas.strategies import MarketingGapAnalysisSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_marketing_gap_analysis(grounding_context: dict) -> tuple[MarketingGapAnalysisSchema, str]:
    """Identify specific marketing, messaging, content, SEO, and conversion gaps."""
    instruction = (
        "You are a growth marketing auditor.\n"
        "Identify concrete gaps across all 6 categories:\n"
        "1. missing_marketing_channels\n"
        "2. weak_brand_messaging\n"
        "3. content_gaps\n"
        "4. seo_gaps\n"
        "5. audience_engagement_opportunities\n"
        "6. conversion_improvement_opportunities\n"
        "Every gap must reference observed business or competitor evidence and include a specific recommended_fix."
    )
    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=MarketingGapAnalysisSchema,
        error_code="MARKETING_GAP_FAILED",
    )
