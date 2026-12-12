from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.business import Business
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.schemas.seo import (
    ContentTopicSuggestionSchema,
    KeywordRecommendationSchema,
    SeoActionItemSchema,
    SeoAnalyzeRequest,
    SeoContentGapSchema,
    SeoIntelligenceResponse,
)
from app.seo.content_gap_analyzer import analyze_seo_content_gaps
from app.seo.keyword_research import generate_keyword_research
from app.seo.seo_analyzer import generate_seo_topics_and_action_plan
from app.strategies.context_builder import build_strategy_grounding_context

router = APIRouter(prefix="/api/seo", tags=["SEO Intelligence"])


def _metrics_disclaimer(metrics_source: str) -> str:
    if metrics_source == "live_seo_provider":
        return "Live search metrics retrieved from configured SEO data provider alongside AI-synthesized prioritization."
    return (
        "No external SEO keyword volume API is configured. Competition assessments and volume bands are "
        "AI-estimated for planning purposes and should be validated with Google Keyword Planner or a live SEO tool."
    )


@router.post("/analyze", response_model=SeoIntelligenceResponse)
def run_seo_analysis(
    payload: SeoAnalyzeRequest,
    db: Session = Depends(get_db),
) -> SeoIntelligenceResponse:
    business = db.get(Business, payload.business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    grounding_context = build_strategy_grounding_context(db, business)
    kw_bundle, model_name, metrics_source = generate_keyword_research(grounding_context)
    gaps, _ = analyze_seo_content_gaps(grounding_context)
    synthesis, _ = generate_seo_topics_and_action_plan(
        grounding_context=grounding_context,
        keywords_summary=[k.model_dump() for k in kw_bundle.keywords],
        content_gaps=gaps.model_dump(),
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
    if strategy is None:
        strategy = MarketingStrategy(
            business_id=business.id,
            version=1,
            status="completed",
            current_stage="seo_only",
            progress_pct=100,
            generation_mode="live_ai",
            model_name=model_name,
            brand_positioning_json={},
            opportunities_json={},
        )
        db.add(strategy)
        db.flush()

    # Replace previous SEO recommendations for this strategy
    db.execute(delete(SEORecommendation).where(SEORecommendation.strategy_id == strategy.id))
    for kw in kw_bundle.keywords:
        db.add(
            SEORecommendation(
                strategy_id=strategy.id,
                keyword=kw.keyword[:220],
                cluster=kw.keyword_type[:120],
                search_intent=kw.search_intent[:40],
                funnel_stage=kw.funnel_stage[:20],
                estimated_volume_band=kw.estimated_volume_band[:60],
                estimated_difficulty=kw.relevance_score,
                priority_score=kw.priority_score,
                target_page_idea=f"{kw.suggested_landing_page} — {kw.business_relevance}",
                data_provenance=metrics_source,
            )
        )

    pos_json = dict(strategy.brand_positioning_json or {})
    pos_json["seo_intelligence"] = {
        "metrics_source": metrics_source,
        "keywords": [k.model_dump() for k in kw_bundle.keywords],
        "content_gaps": gaps.model_dump(),
        "content_topics": [t.model_dump() for t in synthesis.content_topics],
        "action_plan": [a.model_dump() for a in synthesis.action_plan],
    }
    strategy.brand_positioning_json = pos_json
    db.commit()

    return SeoIntelligenceResponse(
        business_id=business.id,
        business_name=business.name,
        metrics_source=metrics_source,
        metrics_disclaimer=_metrics_disclaimer(metrics_source),
        keywords=kw_bundle.keywords,
        content_gaps=gaps,
        content_topics=synthesis.content_topics,
        action_plan=synthesis.action_plan,
    )


@router.get("/{business_id}", response_model=SeoIntelligenceResponse)
def get_seo_intelligence(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> SeoIntelligenceResponse:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    strategy = (
        db.execute(
            select(MarketingStrategy)
            .where(MarketingStrategy.business_id == business.id)
            .order_by(MarketingStrategy.version.desc())
        )
        .scalars()
        .first()
    )
    seo_data = ((strategy.brand_positioning_json or {}).get("seo_intelligence") if strategy else None)
    if not seo_data:
        raise AppException(
            "No SEO intelligence generated for this business yet.",
            status_code=404,
            code="SEO_ANALYSIS_NOT_FOUND",
        )

    metrics_source = seo_data.get("metrics_source", "ai_estimated")
    return SeoIntelligenceResponse(
        business_id=business.id,
        business_name=business.name,
        metrics_source=metrics_source,
        metrics_disclaimer=_metrics_disclaimer(metrics_source),
        keywords=[KeywordRecommendationSchema.model_validate(k) for k in seo_data.get("keywords", [])],
        content_gaps=SeoContentGapSchema.model_validate(seo_data.get("content_gaps", {})),
        content_topics=[
            ContentTopicSuggestionSchema.model_validate(t)
            for t in seo_data.get("content_topics", [])
        ],
        action_plan=[SeoActionItemSchema.model_validate(a) for a in seo_data.get("action_plan", [])],
    )
