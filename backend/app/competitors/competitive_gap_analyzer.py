from app.schemas.competitive_intelligence import CompetitiveGapBundleSchema
from app.strategies.context_builder import run_gemini_structured_task


def analyze_competitive_gaps(
    context_a: dict,
    context_b: dict,
    industry: str,
    target_market: str,
) -> CompetitiveGapBundleSchema:
    """Identify content gaps, SEO gaps, and untapped opportunities neither business addresses."""
    payload = {
        "industry": industry,
        "target_market": target_market,
        "business_a": context_a,
        "business_b": context_b,
    }
    instruction = (
        "You are a competitive content & SEO strategist.\n"
        "Compare Business A and Business B to produce:\n"
        "1. content_gaps (business_a_themes, business_b_themes, shared_topics, missing_topics, "
        "untapped_content_opportunities, platform_specific_differences)\n"
        "2. seo_gaps (shared_keyword_opportunities, unique_keyword_themes, missing_keyword_clusters, "
        "search_intent_opportunities, missing_landing_pages, content_topic_opportunities)\n"
        "3. untapped_opportunities (3-5 opportunities neither business addresses effectively).\n"
        "Do NOT reproduce copyrighted competitor copy."
    )
    result, _ = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=payload,
        response_schema=CompetitiveGapBundleSchema,
        error_code="COMPETITIVE_GAP_FAILED",
    )
    return result
