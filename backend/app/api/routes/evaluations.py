from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends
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
from app.schemas.evaluation import (
    BeforeAfterComparison,
    BeforeAfterCriterionDelta,
    CriterionEvaluationSchema,
    EvaluateRequest,
    OptimizeRequest,
    StrategyEvaluationResponse,
)
from app.strategies.context_builder import build_strategy_grounding_context
from app.strategies.strategy_evaluator import EVALUATION_DISCLAIMER, evaluate_marketing_strategy
from app.strategies.strategy_optimizer import optimize_strategy_from_evaluation

router = APIRouter(prefix="/api/evaluations", tags=["Strategy Evaluation"])


def _load_strategy_artifacts(db: Session, business: Business, strategy: MarketingStrategy):
    competitors = list(
        db.execute(select(Competitor).where(Competitor.business_id == business.id)).scalars().all()
    )
    personas = list(
        db.execute(select(CustomerPersona).where(CustomerPersona.business_id == business.id))
        .scalars()
        .all()
    )
    content_items = list(
        db.execute(
            select(ContentCalendarItem).where(ContentCalendarItem.strategy_id == strategy.id)
        )
        .scalars()
        .all()
    )
    seo_items = list(
        db.execute(select(SEORecommendation).where(SEORecommendation.strategy_id == strategy.id))
        .scalars()
        .all()
    )
    campaigns = list(
        db.execute(select(Campaign).where(Campaign.strategy_id == strategy.id)).scalars().all()
    )
    return competitors, personas, content_items, seo_items, campaigns


def _run_and_save_evaluation(
    db: Session,
    business: Business,
    strategy: MarketingStrategy,
) -> StrategyEvaluation:
    competitors, personas, content_items, seo_items, campaigns = _load_strategy_artifacts(
        db, business, strategy
    )
    overall_score, criteria, qualitative, _ = evaluate_marketing_strategy(
        business=business,
        strategy=strategy,
        competitors=competitors,
        personas=personas,
        content_items=content_items,
        seo_items=seo_items,
        campaigns=campaigns,
    )

    eval_row = StrategyEvaluation(
        strategy_id=strategy.id,
        overall_score=overall_score,
        dimension_scores_json={"criteria": [c.model_dump() for c in criteria]},
        strengths_json=qualitative.strategy_strengths,
        gaps_json=qualitative.missing_elements,
        recommendations_json={
            "risk_analysis": qualitative.risk_analysis,
            "improvement_recommendations": qualitative.improvement_recommendations,
            "priority_action_list": qualitative.priority_action_list,
        },
        summary=qualitative.summary,
        data_provenance="deterministic_rubric_plus_ai",
    )
    db.add(eval_row)
    db.commit()
    db.refresh(eval_row)
    return eval_row


def _to_eval_response(
    business: Business,
    eval_row: StrategyEvaluation,
    before_after: BeforeAfterComparison | None = None,
) -> StrategyEvaluationResponse:
    criteria_raw = (eval_row.dimension_scores_json or {}).get("criteria", [])
    recs_raw = eval_row.recommendations_json or {}
    return StrategyEvaluationResponse(
        evaluation_id=eval_row.id,
        strategy_id=eval_row.strategy_id,
        business_id=business.id,
        business_name=business.name,
        overall_score=eval_row.overall_score,
        disclaimer=EVALUATION_DISCLAIMER,
        summary=eval_row.summary,
        criteria=[CriterionEvaluationSchema.model_validate(c) for c in criteria_raw],
        strategy_strengths=eval_row.strengths_json or [],
        missing_elements=eval_row.gaps_json or [],
        risk_analysis=recs_raw.get("risk_analysis", []),
        improvement_recommendations=recs_raw.get("improvement_recommendations", []),
        priority_action_list=recs_raw.get("priority_action_list", []),
        before_after=before_after,
        evaluated_at=eval_row.evaluated_at,
    )


@router.post("/evaluate", response_model=StrategyEvaluationResponse)
def evaluate_strategy(
    payload: EvaluateRequest,
    db: Session = Depends(get_db),
) -> StrategyEvaluationResponse:
    business = db.get(Business, payload.business_id)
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
    if strategy is None:
        raise AppException(
            "No marketing strategy found to evaluate. Generate a strategy first.",
            status_code=400,
            code="STRATEGY_REQUIRED",
        )

    eval_row = _run_and_save_evaluation(db, business, strategy)
    return _to_eval_response(business, eval_row)


@router.get("/{business_id}", response_model=StrategyEvaluationResponse)
def get_latest_evaluation(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> StrategyEvaluationResponse:
    business = db.get(Business, business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    evals = (
        db.execute(
            select(StrategyEvaluation)
            .join(MarketingStrategy, StrategyEvaluation.strategy_id == MarketingStrategy.id)
            .where(MarketingStrategy.business_id == business.id)
            .order_by(StrategyEvaluation.evaluated_at.desc())
        )
        .scalars()
        .all()
    )
    if not evals:
        raise AppException(
            "No strategy evaluation found for this business yet.",
            status_code=404,
            code="EVALUATION_NOT_FOUND",
        )

    latest = evals[0]
    before_after = None
    if len(evals) >= 2:
        prev = evals[1]
        prev_map = {
            c["criterion"]: c["score"]
            for c in (prev.dimension_scores_json or {}).get("criteria", [])
        }
        deltas = [
            BeforeAfterCriterionDelta(
                criterion=c["criterion"],
                before_score=prev_map.get(c["criterion"], 0.0),
                after_score=c["score"],
                max_score=c["max_score"],
                delta=round(c["score"] - prev_map.get(c["criterion"], 0.0), 1),
            )
            for c in (latest.dimension_scores_json or {}).get("criteria", [])
        ]
        before_after = BeforeAfterComparison(
            before_overall_score=prev.overall_score,
            after_overall_score=latest.overall_score,
            overall_delta=round(latest.overall_score - prev.overall_score, 1),
            criterion_deltas=deltas,
        )

    return _to_eval_response(business, latest, before_after=before_after)


@router.post("/optimize", response_model=StrategyEvaluationResponse)
def optimize_and_reevaluate_strategy(
    payload: OptimizeRequest,
    db: Session = Depends(get_db),
) -> StrategyEvaluationResponse:
    business = db.get(Business, payload.business_id)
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
    if strategy is None:
        raise AppException("No marketing strategy found to optimize.", status_code=400, code="STRATEGY_REQUIRED")

    # Ensure we have a baseline evaluation
    prev_eval = (
        db.execute(
            select(StrategyEvaluation)
            .where(StrategyEvaluation.strategy_id == strategy.id)
            .order_by(StrategyEvaluation.evaluated_at.desc())
        )
        .scalars()
        .first()
    )
    if prev_eval is None:
        prev_eval = _run_and_save_evaluation(db, business, strategy)

    weak_notes = [
        f"{c['criterion']} ({c['score']}/{c['max_score']}): {', '.join(c.get('improvements', []))}"
        for c in (prev_eval.dimension_scores_json or {}).get("criteria", [])
        if c.get("pct", 100) < 85
    ]

    grounding_context = build_strategy_grounding_context(db, business)
    revision, model_name = optimize_strategy_from_evaluation(
        grounding_context=grounding_context,
        strategy=strategy,
        weak_criteria_notes=weak_notes,
        user_instructions=payload.revision_instructions,
    )

    # Create revised strategy version preserving linked SEO/Calendar/Campaigns
    pos_json = dict(strategy.brand_positioning_json or {})
    pos_json["brand_intelligence"] = revision.brand_intelligence.model_dump()
    revised_strategy = MarketingStrategy(
        business_id=business.id,
        version=strategy.version + 1,
        status="completed",
        current_stage="optimized",
        progress_pct=100,
        generation_mode="live_ai",
        model_name=model_name,
        brand_positioning_json=pos_json,
        opportunities_json=strategy.opportunities_json,
        platform_strategies_json=(
            revision.platform_strategies.model_dump()
            if revision.platform_strategies
            else strategy.platform_strategies_json
        ),
        completed_at=datetime.now(timezone.utc),
    )
    db.add(revised_strategy)
    db.flush()

    # Re-link existing calendar, SEO, and campaign records to revised version for fair re-evaluation
    for item in db.execute(select(ContentCalendarItem).where(ContentCalendarItem.strategy_id == strategy.id)).scalars().all():
        item.strategy_id = revised_strategy.id
    for kw in db.execute(select(SEORecommendation).where(SEORecommendation.strategy_id == strategy.id)).scalars().all():
        kw.strategy_id = revised_strategy.id
    for cmp in db.execute(select(Campaign).where(Campaign.strategy_id == strategy.id)).scalars().all():
        cmp.strategy_id = revised_strategy.id

    db.commit()
    db.refresh(revised_strategy)

    new_eval = _run_and_save_evaluation(db, business, revised_strategy)

    prev_map = {
        c["criterion"]: c["score"]
        for c in (prev_eval.dimension_scores_json or {}).get("criteria", [])
    }
    deltas = [
        BeforeAfterCriterionDelta(
            criterion=c["criterion"],
            before_score=prev_map.get(c["criterion"], 0.0),
            after_score=c["score"],
            max_score=c["max_score"],
            delta=round(c["score"] - prev_map.get(c["criterion"], 0.0), 1),
        )
        for c in (new_eval.dimension_scores_json or {}).get("criteria", [])
    ]
    before_after = BeforeAfterComparison(
        before_overall_score=prev_eval.overall_score,
        after_overall_score=new_eval.overall_score,
        overall_delta=round(new_eval.overall_score - prev_eval.overall_score, 1),
        criterion_deltas=deltas,
    )
    return _to_eval_response(business, new_eval, before_after=before_after)
