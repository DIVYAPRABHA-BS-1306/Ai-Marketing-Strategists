from app.schemas.content import GeneratedCalendarEntrySchema
from app.strategies.context_builder import run_gemini_structured_task


def regenerate_single_post(
    grounding_context: dict,
    day_number: int,
    platform: str,
    target_persona: str,
    existing_titles: list[str],
    brand_voice: list[str],
) -> tuple[GeneratedCalendarEntrySchema, str]:
    """Regenerate an individual content calendar post while avoiding existing topics."""
    enriched = {
        **grounding_context,
        "target_slot": {
            "day_number": day_number,
            "platform": platform,
            "target_persona": target_persona,
            "brand_voice": brand_voice,
            "existing_calendar_titles_to_avoid": existing_titles[:30],
        },
    }

    instruction = (
        "You are a senior copywriter regenerating ONE specific post in a 30-day calendar.\n"
        f"Generate a fresh, original post for Day {day_number} on {platform} targeting {target_persona}.\n"
        "Do NOT repeat any of the existing_calendar_titles_to_avoid. Keep brand voice authentic and CTA clear."
    )

    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=enriched,
        response_schema=GeneratedCalendarEntrySchema,
        error_code="POST_REGENERATION_FAILED",
    )
