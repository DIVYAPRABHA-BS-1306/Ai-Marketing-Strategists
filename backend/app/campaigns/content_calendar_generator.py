from datetime import date, timedelta

from app.schemas.content import GeneratedCalendarBundleSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_30_day_content_calendar(
    grounding_context: dict,
    brand_intelligence: dict,
    personas: list[dict],
    platform_strategies: dict,
) -> tuple[GeneratedCalendarBundleSchema, str]:
    """Generate a complete 30-day multi-platform content calendar via Gemini."""
    enriched_context = {
        **grounding_context,
        "brand_intelligence": brand_intelligence,
        "personas": personas,
        "platform_strategies": platform_strategies,
    }

    instruction = (
        "You are a senior social media & content marketing director.\n"
        "Generate a COMPLETE 30-day content calendar (exactly 30 items, day_number 1 through 30).\n"
        "PLATFORMS TO COVER: Instagram, Facebook, LinkedIn, and Google Business Profile (where applicable).\n"
        "ALLOWED CONTENT FORMATS: Reels, Carousels, Static images, Stories, Short videos, "
        "Educational posts, Case studies, Polls, Testimonials, Promotional posts.\n"
        "STRICT RULES:\n"
        "1. Every single day 1..30 must have a unique, non-repetitive post_title and content_theme.\n"
        "2. Maintain the business's brand voice and align every post with a concrete marketing_objective.\n"
        "3. Adapt content formats and captions natively to each platform (never copy-paste captions or competitor copy).\n"
        "4. Include 3-5 relevant hashtags per post (empty list or minimal for Google Business Profile).\n"
        "5. Include a specific suggested_visual_concept and clear CTA on every entry."
    )

    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=enriched_context,
        response_schema=GeneratedCalendarBundleSchema,
        error_code="CONTENT_CALENDAR_GENERATION_FAILED",
    )


def compute_scheduled_date(day_number: int, start_date: date | None = None) -> str:
    base = start_date or (date.today() + timedelta(days=1))
    return (base + timedelta(days=max(0, day_number - 1))).isoformat()
