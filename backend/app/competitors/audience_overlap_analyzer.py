from app.schemas.competitive_intelligence import AudienceOverlapSchema
from app.strategies.context_builder import run_gemini_structured_task


def analyze_audience_overlap(
    context_a: dict,
    context_b: dict,
    industry: str,
    target_market: str,
) -> AudienceOverlapSchema:
    """Synthesize AI-hypothesis audience overlap, unique segments, and underserved audiences."""
    payload = {
        "industry": industry,
        "target_market": target_market,
        "business_a": context_a,
        "business_b": context_b,
    }
    instruction = (
        "You are a market segmentation strategist.\n"
        "Analyze Business A and Business B to identify:\n"
        "- shared_audience_segments\n"
        "- business_a_unique_segments\n"
        "- business_b_unique_segments\n"
        "- different_pain_points\n"
        "- different_purchasing_motivations\n"
        "- underserved_audiences\n"
        "Set business_a_unique_pct, shared_pct, and business_b_unique_pct to sum to 100.\n"
        "IMPORTANT: Treat all audience overlap findings as AI-generated hypotheses based on public positioning."
    )
    result, _ = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=payload,
        response_schema=AudienceOverlapSchema,
        error_code="AUDIENCE_OVERLAP_FAILED",
    )
    return result
