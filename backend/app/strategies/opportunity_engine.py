from app.schemas.strategies import OpportunityListSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_marketing_opportunities(grounding_context: dict) -> tuple[OpportunityListSchema, str]:
    """Generate prioritized marketing opportunities ranked by impact vs. effort."""
    instruction = (
        "You are a VP of Growth prioritizing marketing initiatives.\n"
        "Generate 4 to 7 prioritized marketing opportunities connected directly to evidence from the "
        "business website analysis and competitor comparison.\n"
        "For each opportunity provide: opportunity_title, description, business_impact_score (1-100), "
        "business_impact ('High'|'Medium'|'Low'), estimated_effort_score (1-100), "
        "estimated_effort ('Low'|'Medium'|'High'), priority ('P0 Critical'|'P1 High'|'P2 Medium'), "
        "reasoning, recommended_next_action, and evidence_source."
    )
    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=OpportunityListSchema,
        error_code="OPPORTUNITY_ENGINE_FAILED",
    )
