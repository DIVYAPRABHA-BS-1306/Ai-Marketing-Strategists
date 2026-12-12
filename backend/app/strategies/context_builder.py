import json
import logging
from typing import TypeVar

from google.genai import types
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.gemini_service import GeminiService
from app.core.exceptions import AppException
from app.models.business import Business
from app.models.competitor import Competitor
from app.models.website_analysis import WebsiteAnalysis

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


def build_strategy_grounding_context(db: Session, business: Business) -> dict:
    """Assemble verified business website analysis and competitor intelligence into one context dict."""
    latest_analysis = (
        db.execute(
            select(WebsiteAnalysis)
            .where(WebsiteAnalysis.business_id == business.id)
            .order_by(WebsiteAnalysis.analyzed_at.desc())
        )
        .scalars()
        .first()
    )
    competitors = (
        db.execute(
            select(Competitor)
            .where(Competitor.business_id == business.id)
            .order_by(Competitor.threat_score.desc())
        )
        .scalars()
        .all()
    )

    signals = latest_analysis.extracted_signals_json if latest_analysis else {}
    ai_website = signals.get("ai_analysis", {})

    return {
        "business": {
            "name": business.name,
            "website_url": business.website_url,
            "industry": business.industry,
            "target_region": business.target_region,
            "primary_goal": business.primary_goal,
        },
        "website_analysis": {
            "page_title": latest_analysis.page_title if latest_analysis else "Not available",
            "meta_description": latest_analysis.meta_description if latest_analysis else "Not available",
            "headings": signals.get("headings", [])[:20],
            "ctas": signals.get("ctas", [])[:12],
            "pricing_info": signals.get("pricing_info", "Not available"),
            "ai_summary": ai_website,
        },
        "competitors": [
            {
                "name": c.name,
                "website_url": c.website_url,
                "positioning": c.positioning,
                "threat_score": c.threat_score,
                "strengths": c.strengths_json,
                "weaknesses": c.weaknesses_json,
                "differentiation_gap": c.differentiation_gap,
                "ai_inference": (c.details_json or {}).get("ai_inference", {}),
            }
            for c in competitors
        ],
    }


def _strip_heavy_schema_constraints(node: object) -> object:
    """Remove numeric bounds and array length constraints that exceed Gemini's serving state limit."""
    blocked_keys = {
        "minimum",
        "maximum",
        "exclusiveMinimum",
        "exclusiveMaximum",
        "minItems",
        "maxItems",
        "minLength",
        "maxLength",
        "format",
    }
    if isinstance(node, dict):
        return {
            k: _strip_heavy_schema_constraints(v)
            for k, v in node.items()
            if k not in blocked_keys
        }
    if isinstance(node, list):
        return [_strip_heavy_schema_constraints(item) for item in node]
    return node


def run_gemini_structured_task(
    instruction: str,
    grounding_context: dict,
    response_schema: type[T],
    error_code: str,
) -> tuple[T, str]:
    """Execute a structured Gemini API call grounded in business + competitor evidence."""
    gemini = GeminiService()
    client = gemini.get_client()
    if client is None:
        raise AppException(
            "GEMINI_API_KEY is not configured in backend/.env. Live AI strategy generation requires a Gemini API key.",
            status_code=503,
            code="GEMINI_NOT_CONFIGURED",
        )

    prompt = (
        f"{instruction}\n\n"
        "EVIDENCE & GROUNDING RULES:\n"
        "- Connect every insight and recommendation to specific evidence from the business or competitor data below.\n"
        "- Avoid generic marketing platitudes.\n"
        "- If supporting data is absent, state 'Not available' or mark clearly as a hypothesis.\n\n"
        f"GROUNDING DATA:\n{json.dumps(grounding_context, ensure_ascii=False)}"
    )

    clean_schema = _strip_heavy_schema_constraints(response_schema.model_json_schema())

    try:
        response = client.models.generate_content(
            model=gemini.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=clean_schema,
                temperature=0.25,
            ),
        )
        if not response.text:
            raise ValueError("Gemini returned an empty response.")
        return response_schema.model_validate_json(response.text), gemini.model_name
    except AppException:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("Gemini strategy task %s failed: %s", error_code, exc)
        raise AppException(
            f"Strategy generation failed ({error_code}): {exc}",
            status_code=502,
            code=error_code,
        ) from exc
