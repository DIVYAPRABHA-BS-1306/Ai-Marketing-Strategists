from app.schemas.seo import SeoContentGapSchema
from app.strategies.context_builder import run_gemini_structured_task


def analyze_seo_content_gaps(grounding_context: dict) -> tuple[SeoContentGapSchema, str]:
    """Identify topics competitors cover, missing landing pages, articles, long-tail & local SEO gaps."""
    instruction = (
        "You are an SEO content gap auditor.\n"
        "Compare the primary business website against its analyzed competitors to identify:\n"
        "1. competitor_covered_topics (topics rivals target that the business misses)\n"
        "2. missing_landing_pages (commercial/comparison/solution pages needed)\n"
        "3. missing_educational_articles (TOFU/MOFU guides)\n"
        "4. long_tail_opportunities (specific low-competition long-tail angles)\n"
        "5. local_search_opportunities (regional/local intent opportunities based on target_region)."
    )
    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=SeoContentGapSchema,
        error_code="SEO_CONTENT_GAP_FAILED",
    )
