from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.business import Business
from app.models.campaign import Campaign
from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.models.strategy_evaluation import StrategyEvaluation
from app.models.website_analysis import WebsiteAnalysis
from app.reports.csv_exporter import (
    export_competitors_csv,
    export_content_calendar_csv,
    export_evaluation_csv,
    export_seo_csv,
    export_strategy_summary_csv,
)
from app.reports.pdf_generator import generate_strategy_pdf

router = APIRouter(prefix="/api/reports", tags=["Reports & Exports"])

ExportType = Literal["content-calendar", "seo", "competitors", "evaluation", "strategy"]


def _load_bundle(db: Session, business_id: UUID):
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    website_analysis = (
        db.execute(
            select(WebsiteAnalysis)
            .where(WebsiteAnalysis.business_id == business.id)
            .order_by(WebsiteAnalysis.analyzed_at.desc())
        )
        .scalars()
        .first()
    )
    competitors = list(
        db.execute(select(Competitor).where(Competitor.business_id == business.id)).scalars().all()
    )
    personas = list(
        db.execute(select(CustomerPersona).where(CustomerPersona.business_id == business.id))
        .scalars()
        .all()
    )
    strategy = (
        db.execute(
            select(MarketingStrategy)
            .where(MarketingStrategy.business_id == business.id)
            .order_by(MarketingStrategy.version.desc())
        )
        .scalars()
        .first()
    )

    content_items = (
        list(
            db.execute(
                select(ContentCalendarItem)
                .where(ContentCalendarItem.strategy_id == strategy.id)
                .order_by(ContentCalendarItem.day_number.asc())
            )
            .scalars()
            .all()
        )
        if strategy
        else []
    )
    seo_items = (
        list(
            db.execute(
                select(SEORecommendation)
                .where(SEORecommendation.strategy_id == strategy.id)
                .order_by(SEORecommendation.priority_score.desc())
            )
            .scalars()
            .all()
        )
        if strategy
        else []
    )
    campaigns = (
        list(db.execute(select(Campaign).where(Campaign.strategy_id == strategy.id)).scalars().all())
        if strategy
        else []
    )
    evaluation = (
        db.execute(
            select(StrategyEvaluation)
            .where(StrategyEvaluation.strategy_id == strategy.id)
            .order_by(StrategyEvaluation.evaluated_at.desc())
        )
        .scalars()
        .first()
        if strategy
        else None
    )

    return (
        business,
        website_analysis,
        competitors,
        personas,
        strategy,
        content_items,
        seo_items,
        campaigns,
        evaluation,
    )


@router.get("/{business_id}/pdf")
def download_executive_pdf(business_id: UUID, db: Session = Depends(get_db)) -> Response:
    bundle = _load_bundle(db, business_id)
    pdf_bytes = generate_strategy_pdf(*bundle)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="strategy-report-{business_id}.pdf"'},
    )


@router.get("/{business_id}/csv/{export_type}")
def download_csv_export(
    business_id: UUID,
    export_type: ExportType,
    db: Session = Depends(get_db),
) -> Response:
    (
        _business,
        _wa,
        competitors,
        _personas,
        strategy,
        content_items,
        seo_items,
        _campaigns,
        evaluation,
    ) = _load_bundle(db, business_id)

    if export_type == "content-calendar":
        csv_text = export_content_calendar_csv(content_items)
    elif export_type == "seo":
        csv_text = export_seo_csv(seo_items)
    elif export_type == "competitors":
        csv_text = export_competitors_csv(competitors)
    elif export_type == "evaluation":
        csv_text = export_evaluation_csv(evaluation)
    else:
        csv_text = export_strategy_summary_csv(strategy)

    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{export_type}-{business_id}.csv"'},
    )


@router.get("/{business_id}/history")
def get_strategy_history(business_id: UUID, db: Session = Depends(get_db)) -> dict:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    strategies = (
        db.execute(
            select(MarketingStrategy)
            .where(MarketingStrategy.business_id == business.id)
            .order_by(MarketingStrategy.version.desc())
        )
        .scalars()
        .all()
    )

    history = []
    for s in strategies:
        evals = (
            db.execute(
                select(StrategyEvaluation)
                .where(StrategyEvaluation.strategy_id == s.id)
                .order_by(StrategyEvaluation.evaluated_at.desc())
            )
            .scalars()
            .all()
        )
        bi = (s.brand_positioning_json or {}).get("brand_intelligence", {})
        history.append(
            {
                "strategy_id": str(s.id),
                "version": s.version,
                "stage": s.current_stage,
                "brand_positioning": bi.get("brand_positioning", "Not available"),
                "created_at": s.created_at.isoformat(),
                "evaluations": [
                    {
                        "evaluation_id": str(ev.id),
                        "overall_score": ev.overall_score,
                        "evaluated_at": ev.evaluated_at.isoformat(),
                    }
                    for ev in evals
                ],
            }
        )

    return {"business_id": str(business.id), "business_name": business.name, "versions": history}
