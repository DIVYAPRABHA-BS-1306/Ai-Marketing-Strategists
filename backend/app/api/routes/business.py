import logging
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analysis.website_analyzer import analyze_website_with_gemini
from app.analysis.website_scraper import scrape_public_website
from app.core.exceptions import AppException
from app.core.security import hash_password
from app.db.session import get_db
from app.models.business import Business
from app.models.campaign import Campaign
from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.models.strategy_evaluation import StrategyEvaluation
from app.models.user import User
from app.models.website_analysis import WebsiteAnalysis
from app.schemas.business import (
    BusinessAnalyzeRequest,
    BusinessAnalyzeResponse,
    BusinessResponse,
    ExtractedSourcePage,
    WebsiteAIAnalysisPayload,
    WebsiteAnalysisResponse,
)

router = APIRouter(prefix="/api/business", tags=["Business Analysis"])
logger = logging.getLogger(__name__)


def _get_or_create_system_user(db: Session) -> User:
    """Resolve a default workspace owner until JWT login is enforced on business routes."""
    system_email = "workspace@sparkdigit.local"
    user = db.execute(select(User).where(User.email == system_email)).scalar_one_or_none()
    if user is None:
        user = User(
            email=system_email,
            full_name="Workspace Owner",
            hashed_password=hash_password("system-placeholder-not-for-login"),
        )
        db.add(user)
        db.flush()
    return user


def _to_business_response(biz: Business) -> BusinessResponse:
    return BusinessResponse(
        id=biz.id,
        name=biz.name,
        website_url=biz.website_url,
        industry=biz.industry,
        target_region=biz.target_region,
        monthly_budget=biz.monthly_budget,
        currency=biz.currency,
        primary_goal=biz.primary_goal,
        is_demo=biz.is_demo,
        created_at=biz.created_at,
        updated_at=biz.updated_at,
    )


def _to_analysis_response(record: WebsiteAnalysis) -> WebsiteAnalysisResponse:
    signals = record.extracted_signals_json or {}
    ai_raw = signals.get("ai_analysis")
    ai_payload = WebsiteAIAnalysisPayload.model_validate(ai_raw) if ai_raw else None
    source_pages = [
        ExtractedSourcePage.model_validate(page) for page in signals.get("source_pages", [])
    ]
    return WebsiteAnalysisResponse(
        id=record.id,
        business_id=record.business_id,
        url=record.url,
        status=record.status,
        extraction_method=record.extraction_method,
        page_title=record.page_title,
        meta_description=record.meta_description,
        contact_info=signals.get("contact_info", "Not available"),
        pricing_info=signals.get("pricing_info", "Not available"),
        headings=signals.get("headings", []),
        ctas=signals.get("ctas", []),
        internal_links=signals.get("internal_links", []),
        source_pages=source_pages,
        ai_analysis=ai_payload,
        model_name=signals.get("model_name"),
        data_provenance=record.data_provenance,
        analyzed_at=record.analyzed_at,
    )


@router.get("", response_model=list[BusinessResponse])
def list_businesses(db: Session = Depends(get_db)) -> list[BusinessResponse]:
    rows = db.execute(select(Business).order_by(Business.created_at.desc())).scalars().all()
    return [_to_business_response(row) for row in rows]


@router.post("/analyze", response_model=BusinessAnalyzeResponse)
def analyze_business_website(
    payload: BusinessAnalyzeRequest,
    db: Session = Depends(get_db),
) -> BusinessAnalyzeResponse:
    """Validate URL, scrape public pages, extract clean signals, and run Gemini AI analysis."""
    logger.info("Starting website analysis for %s", payload.website_url)
    bundle = scrape_public_website(payload.website_url)
    ai_result, model_name = analyze_website_with_gemini(bundle)

    owner = _get_or_create_system_user(db)
    resolved_name = (
        payload.business_name.strip()
        if payload.business_name and payload.business_name.strip()
        else (ai_result.business_name if ai_result.business_name != "Not available" else bundle.primary_title)
    )
    resolved_industry = (
        payload.industry.strip()
        if payload.industry and payload.industry.strip()
        else ai_result.industry
    )
    resolved_region = (
        payload.target_region.strip()
        if payload.target_region and payload.target_region.strip()
        else "Global"
    )
    resolved_goal = (
        payload.primary_goal.strip()
        if payload.primary_goal and payload.primary_goal.strip()
        else ai_result.value_proposition
    )

    business = Business(
        user_id=owner.id,
        name=resolved_name,
        website_url=bundle.root_url,
        industry=resolved_industry,
        target_region=resolved_region,
        monthly_budget=payload.monthly_budget if payload.monthly_budget is not None else 0.0,
        currency="USD",
        primary_goal=resolved_goal,
        is_demo=False,
    )
    db.add(business)
    db.flush()

    methods_used = {p.extraction_method for p in bundle.pages}
    primary_method = "playwright" if "playwright" in methods_used else "httpx_bs4"

    signals_payload = {
        "contact_info": bundle.contact_info,
        "pricing_info": bundle.pricing_info,
        "headings": bundle.all_headings,
        "ctas": bundle.all_ctas,
        "internal_links": bundle.internal_links,
        "source_pages": [
            {
                "url": p.url,
                "page_type": p.page_type,
                "extraction_method": p.extraction_method,
                "title": p.title,
                "meta_description": p.meta_description,
                "headings": p.headings,
                "ctas": p.ctas,
                "word_count": p.word_count,
            }
            for p in bundle.pages
        ],
        "ai_analysis": ai_result.model_dump(),
        "model_name": model_name,
    }

    analysis = WebsiteAnalysis(
        business_id=business.id,
        url=bundle.root_url,
        status="completed",
        extraction_method=primary_method,
        page_title=bundle.primary_title,
        meta_description=bundle.primary_meta_description,
        extracted_signals_json=signals_payload,
        opportunities_json=ai_result.website_conversion_gaps,
        data_provenance="live_crawl",
    )
    db.add(analysis)
    db.commit()
    db.refresh(business)
    db.refresh(analysis)

    return BusinessAnalyzeResponse(
        business=_to_business_response(business),
        analysis=_to_analysis_response(analysis),
    )


@router.get("/{business_id}", response_model=BusinessResponse)
def get_business(business_id: UUID, db: Session = Depends(get_db)) -> BusinessResponse:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")
    return _to_business_response(business)


@router.get("/{business_id}/analysis", response_model=WebsiteAnalysisResponse)
def get_business_analysis(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> WebsiteAnalysisResponse:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    analysis = (
        db.execute(
            select(WebsiteAnalysis)
            .where(WebsiteAnalysis.business_id == business_id)
            .order_by(WebsiteAnalysis.analyzed_at.desc())
        )
        .scalars()
        .first()
    )
    if analysis is None:
        raise AppException(
            "No website analysis found for this business.",
            status_code=404,
            code="ANALYSIS_NOT_FOUND",
        )
    return _to_analysis_response(analysis)


@router.get("/{business_id}/dashboard")
def get_business_dashboard(business_id: UUID, db: Session = Depends(get_db)) -> dict:
    """Return live PostgreSQL KPIs and latest module summaries for the Overview dashboard."""
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    total_businesses = db.query(Business).count()
    latest_analysis = (
        db.execute(
            select(WebsiteAnalysis)
            .where(WebsiteAnalysis.business_id == business.id)
            .order_by(WebsiteAnalysis.analyzed_at.desc())
        )
        .scalars()
        .first()
    )
    competitors = list(
        db.execute(
            select(Competitor)
            .where(Competitor.business_id == business.id)
            .order_by(Competitor.threat_score.desc())
        )
        .scalars()
        .all()
    )
    strategies = list(
        db.execute(
            select(MarketingStrategy)
            .where(MarketingStrategy.business_id == business.id)
            .order_by(MarketingStrategy.version.desc())
        )
        .scalars()
        .all()
    )
    latest_strategy = strategies[0] if strategies else None

    content_items = (
        list(
            db.execute(
                select(ContentCalendarItem)
                .where(ContentCalendarItem.strategy_id == latest_strategy.id)
                .order_by(ContentCalendarItem.day_number.asc())
            )
            .scalars()
            .all()
        )
        if latest_strategy
        else []
    )
    seo_items = (
        list(
            db.execute(
                select(SEORecommendation)
                .where(SEORecommendation.strategy_id == latest_strategy.id)
                .order_by(SEORecommendation.priority_score.desc())
            )
            .scalars()
            .all()
        )
        if latest_strategy
        else []
    )
    campaigns = (
        list(
            db.execute(select(Campaign).where(Campaign.strategy_id == latest_strategy.id))
            .scalars()
            .all()
        )
        if latest_strategy
        else []
    )
    latest_eval = (
        db.execute(
            select(StrategyEvaluation)
            .where(StrategyEvaluation.strategy_id == latest_strategy.id)
            .order_by(StrategyEvaluation.evaluated_at.desc())
        )
        .scalars()
        .first()
        if latest_strategy
        else None
    )

    signals = (latest_analysis.extracted_signals_json or {}) if latest_analysis else {}
    plat_json = (latest_strategy.platform_strategies_json or {}) if latest_strategy else {}
    platform_distribution = [
        {
            "platform": pdata.get("platform", key.title()),
            "sharePct": pdata.get("priority_share_pct", 0),
        }
        for key in ("instagram", "facebook", "linkedin", "google")
        if isinstance(plat_json.get(key), dict)
        for pdata in [plat_json[key]]
    ]

    return {
        "business": _to_business_response(business),
        "kpis": {
            "businesses_analyzed": total_businesses,
            "competitors_discovered": len(competitors),
            "strategies_generated": len(strategies),
            "content_pieces_planned": len(content_items),
            "overall_strategy_score": latest_eval.overall_score if latest_eval else None,
        },
        "website_summary": {
            "page_title": latest_analysis.page_title if latest_analysis else None,
            "cta_count": len(signals.get("ctas", [])),
            "headings_count": len(signals.get("headings", [])),
            "source_pages_count": len(signals.get("source_pages", [])),
            "top_gap": ((signals.get("ai_analysis") or {}).get("website_conversion_gaps") or [None])[0],
        }
        if latest_analysis
        else None,
        "competitors": [
            {
                "id": str(c.id),
                "name": c.name,
                "website_url": c.website_url,
                "threat_score": c.threat_score,
                "differentiation_gap": c.differentiation_gap,
            }
            for c in competitors[:4]
        ],
        "platform_distribution": platform_distribution,
        "upcoming_content": [
            {
                "id": str(item.id),
                "day_number": item.day_number,
                "platform": item.platform,
                "topic": item.topic,
                "funnel_stage": item.funnel_stage,
                "status": item.status,
            }
            for item in content_items[:5]
        ],
        "seo_keywords": [
            {
                "keyword": kw.keyword,
                "priority_score": kw.priority_score,
                "estimated_difficulty": kw.estimated_difficulty,
            }
            for kw in seo_items[:6]
        ],
        "campaigns_count": len(campaigns),
        "recommendations": (latest_eval.recommendations_json or {}).get("priority_action_list", [])[:4]
        if latest_eval
        else [],
    }
