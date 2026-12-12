import json
import logging

from google.genai import types
from pydantic import BaseModel, Field

from app.ai.gemini_service import GeminiService
from app.competitors.competitor_scraper import CompetitorScrapedFacts
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class CompetitorAIAnalysis(BaseModel):
    """Structured competitor intelligence synthesized by Gemini API."""

    competitor_name: str
    business_description: str
    products_and_services: list[str]
    target_audience: str
    brand_positioning: str
    value_proposition: str
    website_messaging: str
    content_themes: list[str]

    # 8 required AI intelligence dimensions
    strengths: list[str]
    weaknesses: list[str]
    positioning_differences: str
    product_and_service_differences: str
    content_marketing_patterns: list[str]
    seo_opportunities: list[str]
    possible_audience_overlap: str
    marketing_gaps: list[str]

    threat_score: int = Field(ge=0, le=100)
    price_tier_score: int = Field(ge=0, le=100, description="0=budget/self-serve, 100=enterprise premium")
    feature_depth_score: int = Field(ge=0, le=100, description="0=niche point tool, 100=full suite")


def analyze_competitor_with_gemini(
    facts: CompetitorScrapedFacts,
    primary_business_name: str,
    primary_industry: str,
    primary_value_prop: str,
) -> tuple[CompetitorAIAnalysis, str]:
    """Analyze scraped competitor facts in context of the primary business using Gemini."""
    gemini = GeminiService()
    client = gemini.get_client()
    if client is None:
        raise AppException(
            "GEMINI_API_KEY is not configured in backend/.env. Live AI competitor analysis requires a Gemini API key.",
            status_code=503,
            code="GEMINI_NOT_CONFIGURED",
        )

    payload = {
        "primary_business": {
            "name": primary_business_name,
            "industry": primary_industry,
            "value_proposition": primary_value_prop,
        },
        "competitor_verified_facts": {
            "source_url": facts.source_url,
            "page_title": facts.page_title,
            "meta_description": facts.meta_description,
            "headings": facts.headings,
            "ctas": facts.ctas,
            "pricing_available": facts.pricing_available,
            "main_keywords": facts.main_keywords,
            "summarized_context": facts.summarized_context,
        },
    }

    prompt = (
        "You are a senior competitive intelligence strategist.\n"
        "Analyze ONLY the verified competitor website facts provided below and compare them against the primary business.\n"
        "STRICT RULES:\n"
        "1. Never copy competitor marketing copy verbatim; summarize objectively.\n"
        "2. Never invent facts not supported by the extracted data; return 'Not available' where unknown.\n"
        "3. Clearly identify strengths, weaknesses, positioning/product differences, content patterns, SEO opportunities, audience overlap, and marketing gaps.\n\n"
        f"INPUT DATA:\n{json.dumps(payload, ensure_ascii=False)}"
    )

    try:
        response = client.models.generate_content(
            model=gemini.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=CompetitorAIAnalysis,
                temperature=0.2,
            ),
        )
        if not response.text:
            raise ValueError("Empty response from Gemini.")
        parsed = CompetitorAIAnalysis.model_validate_json(response.text)
        return parsed, gemini.model_name
    except AppException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("Competitor Gemini analysis failed for %s: %s", facts.source_url, exc)
        raise AppException(
            f"Competitor AI analysis failed: {exc}",
            status_code=502,
            code="GEMINI_COMPETITOR_ANALYSIS_FAILED",
        ) from exc
