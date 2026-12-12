import json
import logging

from google.genai import types
from pydantic import BaseModel, Field

from app.ai.gemini_service import GeminiService
from app.analysis.content_extractor import CleanedWebsiteBundle
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class WebsiteAIAnalysis(BaseModel):
    """Structured 13-point marketing intelligence extracted via Gemini API."""

    business_name: str = Field(description="Official business name, or 'Not available'")
    industry: str = Field(description="Primary industry, or 'Not available'")
    business_category: str = Field(description="Specific business category (e.g. B2B SaaS, D2C E-commerce), or 'Not available'")
    products_and_services: list[str] = Field(description="Observed products/services; ['Not available'] if none found")
    target_market: str = Field(description="Primary target market, or 'Not available'")
    likely_customer_segments: list[str] = Field(description="Customer segments evidenced on the site")
    brand_positioning: str = Field(description="How the brand positions itself, or 'Not available'")
    unique_selling_propositions: list[str] = Field(description="Explicit USPs/differentiators")
    brand_tone_and_messaging: str = Field(description="Observed brand voice and messaging style")
    value_proposition: str = Field(description="Core value proposition, or 'Not available'")
    existing_marketing_strengths: list[str] = Field(description="Observed website/messaging strengths")
    potential_marketing_weaknesses: list[str] = Field(description="Observed marketing or clarity weaknesses")
    website_conversion_gaps: list[str] = Field(description="Specific conversion optimization gaps on the site")


def _build_grounding_payload(bundle: CleanedWebsiteBundle) -> dict:
    return {
        "root_url": bundle.root_url,
        "primary_title": bundle.primary_title,
        "primary_meta_description": bundle.primary_meta_description,
        "headings_sample": bundle.all_headings[:25],
        "ctas_found": bundle.all_ctas[:15],
        "contact_info": bundle.contact_info,
        "pricing_info": bundle.pricing_info,
        "pages": [
            {
                "url": p.url,
                "page_type": p.page_type,
                "title": p.title,
                "meta_description": p.meta_description,
                "text_excerpt": p.cleaned_text[:2500],
            }
            for p in bundle.pages
        ],
    }


def analyze_website_with_gemini(bundle: CleanedWebsiteBundle) -> tuple[WebsiteAIAnalysis, str]:
    """Send cleaned website extraction to Gemini API and return structured analysis + model name."""
    gemini = GeminiService()
    client = gemini.get_client()

    if client is None:
        raise AppException(
            "GEMINI_API_KEY is not configured in backend/.env. Live AI website analysis requires a Gemini API key.",
            status_code=503,
            code="GEMINI_NOT_CONFIGURED",
        )

    grounding_data = _build_grounding_payload(bundle)
    prompt = (
        "You are a senior B2B/B2C digital marketing strategist auditing a business website.\n"
        "Analyze ONLY the extracted public website data provided below.\n"
        "STRICT RULES:\n"
        "1. Never assume or invent facts not supported by the extracted website text.\n"
        "2. If a detail cannot be determined from the extracted content, return 'Not available' "
        "(or ['Not available'] for list fields).\n"
        "3. Be concise, specific, and grounded in the actual copy, headings, CTAs, and page URLs.\n\n"
        f"EXTRACTED WEBSITE DATA:\n{json.dumps(grounding_data, ensure_ascii=False)}"
    )

    try:
        response = client.models.generate_content(
            model=gemini.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=WebsiteAIAnalysis,
                temperature=0.2,
            ),
        )
        raw_text = response.text
        if not raw_text:
            raise ValueError("Gemini returned an empty response.")
        parsed = WebsiteAIAnalysis.model_validate_json(raw_text)
        return parsed, gemini.model_name
    except AppException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("Gemini analysis failed for %s: %s", bundle.root_url, exc)
        raise AppException(
            f"Gemini AI analysis failed: {exc}",
            status_code=502,
            code="GEMINI_ANALYSIS_FAILED",
        ) from exc
