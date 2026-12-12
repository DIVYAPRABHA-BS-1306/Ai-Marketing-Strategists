import logging
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.competitors.competitor_analyzer import analyze_competitor_with_gemini
from app.competitors.competitor_comparison import build_competitor_comparison
from app.competitors.competitor_discovery import discover_competitors_via_search
from app.competitors.competitor_scraper import scrape_competitor_website
from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.business import Business
from app.models.competitor import Competitor
from app.models.website_analysis import WebsiteAnalysis
from app.schemas.competitors import (
    CompetitorAnalyzeRequest,
    CompetitorCompareRequest,
    CompetitorCompareResponse,
    CompetitorDiscoverRequest,
    CompetitorDiscoverResponse,
    CompetitorRecordResponse,
    DiscoveredCompetitorResponse,
)

router = APIRouter(prefix="/api/competitors", tags=["Competitor Intelligence"])
logger = logging.getLogger(__name__)


def _to_competitor_response(comp: Competitor) -> CompetitorRecordResponse:
    details = comp.details_json or {}
    return CompetitorRecordResponse(
        id=comp.id,
        business_id=comp.business_id,
        name=comp.name,
        website_url=comp.website_url,
        positioning=comp.positioning,
        strengths=comp.strengths_json or [],
        weaknesses=comp.weaknesses_json or [],
        differentiation_gap=comp.differentiation_gap,
        threat_score=comp.threat_score,
        crawl_status=comp.crawl_status,
        data_provenance=comp.data_provenance,
        verified_facts=details.get("verified_facts", {}),
        ai_inference=details.get("ai_inference", {}),
        created_at=comp.created_at,
    )


def _get_business_or_404(db: Session, business_id: UUID) -> Business:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")
    return business


@router.post("/discover", response_model=CompetitorDiscoverResponse)
def discover_competitors(
    payload: CompetitorDiscoverRequest,
    db: Session = Depends(get_db),
) -> CompetitorDiscoverResponse:
    business = _get_business_or_404(db, payload.business_id)
    latest_analysis = (
        db.execute(
            select(WebsiteAnalysis)
            .where(WebsiteAnalysis.business_id == business.id)
            .order_by(WebsiteAnalysis.analyzed_at.desc())
        )
        .scalars()
        .first()
    )
    ai_data = (latest_analysis.extracted_signals_json or {}).get("ai_analysis", {}) if latest_analysis else {}
    products = ai_data.get("products_and_services", [])
    target_market = ai_data.get("target_market", business.target_region)

    candidates = discover_competitors_via_search(
        business_name=business.name,
        primary_website_url=business.website_url,
        industry=business.industry,
        products_and_services=products,
        target_market=target_market,
        max_results=payload.max_results,
    )
    return CompetitorDiscoverResponse(
        business_id=business.id,
        candidates=[
            DiscoveredCompetitorResponse(
                name=c.name,
                website_url=c.website_url,
                competitor_type=c.competitor_type,
                snippet=c.snippet,
                search_query=c.search_query,
            )
            for c in candidates
        ],
    )


@router.post("/analyze", response_model=list[CompetitorRecordResponse])
def analyze_competitors(
    payload: CompetitorAnalyzeRequest,
    db: Session = Depends(get_db),
) -> list[CompetitorRecordResponse]:
    business = _get_business_or_404(db, payload.business_id)
    created_records: list[Competitor] = []

    for raw_url in payload.competitor_urls:
        facts = scrape_competitor_website(raw_url)
        ai_result, model_name = analyze_competitor_with_gemini(
            facts=facts,
            primary_business_name=business.name,
            primary_industry=business.industry,
            primary_value_prop=business.primary_goal,
        )

        details_json = {
            "verified_facts": {
                "source_url": facts.source_url,
                "scraped_at": facts.scraped_at,
                "extraction_method": facts.extraction_method,
                "page_title": facts.page_title,
                "meta_description": facts.meta_description,
                "headings": facts.headings,
                "ctas": facts.ctas,
                "pricing_available": facts.pricing_available,
                "social_media_links": facts.social_media_links,
                "main_keywords": facts.main_keywords,
                "source_pages": facts.source_pages,
            },
            "ai_inference": {
                **ai_result.model_dump(),
                "model_name": model_name,
            },
        }

        competitor = Competitor(
            business_id=business.id,
            name=ai_result.competitor_name,
            website_url=facts.source_url,
            positioning=ai_result.brand_positioning,
            strengths_json=ai_result.strengths,
            weaknesses_json=ai_result.weaknesses,
            differentiation_gap=ai_result.positioning_differences,
            threat_score=ai_result.threat_score,
            crawl_status="completed",
            data_provenance="live_crawl_and_ai",
            details_json=details_json,
        )
        db.add(competitor)
        created_records.append(competitor)

    db.commit()
    for comp in created_records:
        db.refresh(comp)

    return [_to_competitor_response(comp) for comp in created_records]


@router.get("/{business_id}", response_model=list[CompetitorRecordResponse])
def list_competitors(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> list[CompetitorRecordResponse]:
    _get_business_or_404(db, business_id)
    rows = (
        db.execute(
            select(Competitor)
            .where(Competitor.business_id == business_id)
            .order_by(Competitor.threat_score.desc())
        )
        .scalars()
        .all()
    )
    return [_to_competitor_response(row) for row in rows]


@router.post("/compare", response_model=CompetitorCompareResponse)
def compare_competitors(
    payload: CompetitorCompareRequest,
    db: Session = Depends(get_db),
) -> CompetitorCompareResponse:
    business = _get_business_or_404(db, payload.business_id)
    rows = (
        db.execute(
            select(Competitor)
            .where(Competitor.business_id == business.id)
            .order_by(Competitor.threat_score.desc())
        )
        .scalars()
        .all()
    )
    if not rows:
        raise AppException(
            "No analyzed competitors found for this business yet.",
            status_code=404,
            code="NO_COMPETITORS_TO_COMPARE",
        )
    comparison = build_competitor_comparison(business, list(rows))
    return CompetitorCompareResponse(**comparison)
