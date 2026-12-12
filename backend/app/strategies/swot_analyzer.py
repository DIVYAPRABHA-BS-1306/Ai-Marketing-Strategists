from app.schemas.strategies import SwotAnalysisSchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_swot_analysis(grounding_context: dict) -> tuple[SwotAnalysisSchema, str]:
    """Generate an evidence-backed SWOT analysis."""
    instruction = (
        "You are a senior marketing strategist conducting a SWOT audit.\n"
        "Generate Strengths, Weaknesses, Opportunities, and Threats.\n"
        "For EVERY item, cite the exact evidence_source (e.g. homepage heading, CTA gap, competitor comparison) "
        "and state the strategic_implication."
    )
    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=SwotAnalysisSchema,
        error_code="SWOT_ANALYSIS_FAILED",
    )
