import logging

import httpx

from app.core.config import get_settings
from app.schemas.seo import KeywordResearchBundleSchema
from app.strategies.context_builder import run_gemini_structured_task

logger = logging.getLogger(__name__)


def _fetch_serpapi_volume_hint(keyword: str, api_key: str) -> str | None:
    """Optional live search-result count probe via SerpApi when configured."""
    try:
        resp = httpx.get(
            "https://serpapi.com/search.json",
            params={"q": keyword, "api_key": api_key, "engine": "google"},
            timeout=8.0,
        )
        resp.raise_for_status()
        total = resp.json().get("search_information", {}).get("total_results")
        if total is not None:
            return f"{int(total):,} indexed results (SerpApi)"
    except Exception as exc:  # noqa: BLE001
        logger.debug("SerpApi lookup skipped for '%s': %s", keyword, exc)
    return None


def generate_keyword_research(grounding_context: dict) -> tuple[KeywordResearchBundleSchema, str, str]:
    """Generate categorized SEO keywords via Gemini and optionally enrich via SEO_API_KEY."""
    settings = get_settings()

    instruction = (
        "You are a technical & content SEO strategist.\n"
        "Generate 12 to 20 high-relevance SEO keywords grounded in the business products, target market, "
        "website analysis, and competitor gaps.\n"
        "MUST INCLUDE keywords across these types:\n"
        "- Primary, Secondary, Long-tail, Local SEO (if relevant to target_region), "
        "Commercial, Informational, Transactional.\n"
        "STRICT HONESTY RULES:\n"
        "- Prefix competition_assessment with 'AI-Estimated:' (e.g. 'AI-Estimated: Moderate — dominated by enterprise directories').\n"
        "- Set estimated_volume_band to 'AI-Estimated (No live SEO API connected)'.\n"
        "- Never claim exact monthly search volumes as real telemetry."
    )

    bundle, model_name = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=grounding_context,
        response_schema=KeywordResearchBundleSchema,
        error_code="SEO_KEYWORD_RESEARCH_FAILED",
    )

    metrics_source = "ai_estimated"
    if settings.seo_provider_configured and settings.SEO_DATA_PROVIDER.lower() == "serpapi":
        metrics_source = "live_seo_provider"
        for kw in bundle.keywords[:5]:
            live_hint = _fetch_serpapi_volume_hint(kw.keyword, settings.SEO_API_KEY)
            if live_hint:
                kw.estimated_volume_band = live_hint

    return bundle, model_name, metrics_source
