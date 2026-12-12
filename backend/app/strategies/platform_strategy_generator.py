from app.schemas.strategies import MultiPlatformStrategySchema
from app.strategies.context_builder import run_gemini_structured_task


def generate_platform_strategies(
    grounding_context: dict,
    brand_positioning_summary: dict,
    personas_summary: list[dict],
) -> tuple[MultiPlatformStrategySchema, str]:
    """Generate differentiated marketing strategies for Instagram, Facebook, LinkedIn, and Google."""
    enriched_context = {
        **grounding_context,
        "brand_positioning": brand_positioning_summary,
        "customer_personas": personas_summary,
    }

    instruction = (
        "You are a multi-channel digital marketing director.\n"
        "Generate differentiated, platform-native strategies for ALL FOUR platforms:\n"
        "1. Instagram (visual storytelling, Reels, Carousels, Stories, hashtags, engagement)\n"
        "2. Facebook (audience segments, community building, posts, video, Ads, lead gen)\n"
        "3. LinkedIn (B2B/professional strategy, thought leadership, company page, lead gen, employer branding)\n"
        "4. Google (Search Ads, search intent targeting, Google Business Profile when relevant or 'Not applicable for pure remote/global SaaS', campaign themes, landing pages, conversion keyword groups)\n\n"
        "STRICT RULES:\n"
        "- Do NOT create identical or copy-pasted strategies across platforms.\n"
        "- Adapt messaging, formats, CTAs, and cadence to each platform's audience and purpose.\n"
        "- Do NOT make guaranteed reach, engagement, or sales claims.\n"
        "- Ensure priority_share_pct values across the 4 platforms sum to 100."
    )

    return run_gemini_structured_task(
        instruction=instruction,
        grounding_context=enriched_context,
        response_schema=MultiPlatformStrategySchema,
        error_code="PLATFORM_STRATEGY_FAILED",
    )
