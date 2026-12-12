from app.schemas.strategies import PersonaListSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_customer_personas(grounding_context: dict) -> tuple[PersonaListSchema, str]:
    """Generate 3 to 5 AI-hypothesis customer personas grounded in product & market signals."""
    instruction = (
        "You are a B2B/B2C customer research strategist.\n"
        "Generate 3 to 5 distinct customer personas.\n"
        "IMPORTANT: Treat every persona as an AI-generated hypothesis unless backed by explicit customer research.\n"
        "Include all required fields: persona_name, age_range, occupation, location, demographics "
        "(use 'Not available from website signals' if unsupported), interests, pain_points, needs, "
        "buying_motivations, online_behaviour, preferred_platforms, purchase_decision_factors, "
        "suitable_marketing_messages, and hypothesis_note."
    )
    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=PersonaListSchema,
        error_code="PERSONA_GENERATION_FAILED",
    )
