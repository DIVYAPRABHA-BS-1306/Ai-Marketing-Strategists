from app.schemas.seo import SeoStrategySynthesisSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_seo_topics_and_action_plan(
    grounding_context: dict,
    keywords_summary: list[dict],
    content_gaps: dict,
) -> tuple[SeoStrategySynthesisSchema, str]:
    """Generate SEO content topic briefs and a prioritized 5-category SEO action plan."""
    enriched = {
        **grounding_context,
        "recommended_keywords": keywords_summary[:15],
        "identified_content_gaps": content_gaps,
    }

    instruction = (
        "You are a Head of Organic Growth.\n"
        "Using the keywords and content gaps below, generate:\n"
        "1. content_topics (4 to 6 actionable article/landing page briefs with blog_title, target_keyword, "
        "article_outline, seo_headings, meta_title, meta_description, suggested_url).\n"
        "2. action_plan (6 to 10 prioritized recommendations covering ALL FIVE categories: "
        "'On-page SEO', 'Technical SEO', 'Content SEO', 'Local SEO', 'Internal linking').\n"
        "Connect every recommendation to concrete evidence from the website or competitor analysis."
    )

    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=enriched,
        response_schema=SeoStrategySynthesisSchema,
        error_code="SEO_ACTION_PLAN_FAILED",
    )
