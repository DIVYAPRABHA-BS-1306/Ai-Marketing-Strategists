from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.campaigns.campaign_planner import generate_campaign_plan
from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.business import Business
from app.models.campaign import Campaign
from app.models.marketing_strategy import MarketingStrategy
from app.schemas.campaigns import CampaignPlanRequest, CampaignPlanResponse
from app.strategies.context_builder import build_strategy_grounding_context

router = APIRouter(prefix="/api/campaigns", tags=["Campaign Planner"])


@router.post("/plan", response_model=CampaignPlanResponse)
def plan_campaigns(
    payload: CampaignPlanRequest,
    db: Session = Depends(get_db),
) -> CampaignPlanResponse:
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
        strategy = MarketingStrategy(
            business_id=business.id,
            version=1,
            status="completed",
            current_stage="campaign_only",
            progress_pct=100,
            generation_mode="live_ai",
            brand_positioning_json={},
            opportunities_json={},
        )
        db.add(strategy)
        db.flush()

    grounding_context = build_strategy_grounding_context(db, business)
    opp_json = strategy.opportunities_json or {}
    platform_json = strategy.platform_strategies_json or {}

    plan, _ = generate_campaign_plan(
        grounding_context=grounding_context,
        personas=opp_json.get("personas", []),
        platform_strategies=platform_json,
        request=payload,
        business_name=business.name,
    )

    # Update business budget/region with configured inputs
    business.monthly_budget = payload.total_budget
    business.target_region = payload.target_geography
    business.currency = payload.currency

    # Persist relational Campaign rows
    db.execute(delete(Campaign).where(Campaign.strategy_id == strategy.id))
    for cmp in plan.campaigns:
        share = round((cmp.recommended_budget / payload.total_budget) * 100.0, 1) if payload.total_budget else 0.0
        db.add(
            Campaign(
                strategy_id=strategy.id,
                name=cmp.campaign_name[:180],
                channel=cmp.platform[:80],
                funnel_stage=cmp.funnel_stage[:20],
                objective=cmp.objective,
                allocated_budget=cmp.recommended_budget,
                budget_share_pct=share,
                estimated_kpis_json={"success_kpis": cmp.success_kpis, "cta": cmp.cta},
                data_provenance="estimated_benchmark",
            )
        )

    pos_json = dict(strategy.brand_positioning_json or {})
    pos_json["campaign_plan"] = plan.model_dump(mode="json")
    strategy.brand_positioning_json = pos_json
    db.commit()

    return plan


@router.get("/{business_id}", response_model=CampaignPlanResponse)
def get_campaign_plan(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> CampaignPlanResponse:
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
    plan_data = ((strategy.brand_positioning_json or {}).get("campaign_plan") if strategy else None)
    if not plan_data:
        raise AppException(
            "No campaign plan generated for this business yet.",
            status_code=404,
            code="CAMPAIGN_PLAN_NOT_FOUND",
        )
    return CampaignPlanResponse.model_validate(plan_data)
