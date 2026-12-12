from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.db.session import get_db
from app.models.business import Business
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.schemas.strategies import (
    BrandIntelligenceSchema,
    CustomerPersonaSchema,
    MarketingGapAnalysisSchema,
    MarketingOpportunitySchema,
    MultiPlatformStrategySchema,
    StrategyBundleResponse,
    StrategyGenerateRequest,
    SwotAnalysisSchema,
)
from app.strategies.brand_intelligence import generate_brand_intelligence
from app.strategies.context_builder import build_strategy_grounding_context
from app.strategies.marketing_gap_analyzer import generate_marketing_gap_analysis
from app.strategies.opportunity_engine import generate_marketing_opportunities
from app.strategies.persona_generator import generate_customer_personas
from app.strategies.platform_strategy_generator import generate_platform_strategies
from app.strategies.swot_analyzer import generate_swot_analysis

router = APIRouter(prefix="/api/strategies", tags=["Marketing Strategy"])


def _build_bundle_response(
    business: Business,
    strategy: MarketingStrategy,
) -> StrategyBundleResponse:
    positioning_payload = strategy.brand_positioning_json or {}
    opp_payload = strategy.opportunities_json or {}
    platform_payload = strategy.platform_strategies_json

    return StrategyBundleResponse(
        strategy_id=strategy.id,
        business_id=business.id,
        business_name=business.name,
        version=strategy.version,
        status=strategy.status,
        model_name=strategy.model_name,
        brand_intelligence=BrandIntelligenceSchema.model_validate(
            positioning_payload.get("brand_intelligence", {})
        ),
        swot_analysis=SwotAnalysisSchema.model_validate(
            positioning_payload.get("swot_analysis", {})
        ),
        marketing_gaps=MarketingGapAnalysisSchema.model_validate(
            positioning_payload.get("marketing_gaps", {})
        ),
        personas=[
            CustomerPersonaSchema.model_validate(p)
            for p in opp_payload.get("personas", [])
        ],
        opportunities=[
            MarketingOpportunitySchema.model_validate(o)
            for o in opp_payload.get("opportunities", [])
        ],
        platform_strategies=(
            MultiPlatformStrategySchema.model_validate(platform_payload)
            if platform_payload
            else None
        ),
        created_at=strategy.created_at,
    )


@router.post("/generate", response_model=StrategyBundleResponse)
def generate_marketing_strategy(
    payload: StrategyGenerateRequest,
    db: Session = Depends(get_db),
) -> StrategyBundleResponse:
    business = db.get(Business, payload.business_id)
    if business is None:
        raise AppException("Business not found.", status_code=404, code="BUSINESS_NOT_FOUND")

    grounding_context = build_strategy_grounding_context(db, business)

    brand_intel, model_name = generate_brand_intelligence(grounding_context)
    swot, _ = generate_swot_analysis(grounding_context)
    gaps, _ = generate_marketing_gap_analysis(grounding_context)
    personas_result, _ = generate_customer_personas(grounding_context)
    opportunities_result, _ = generate_marketing_opportunities(grounding_context)
    platform_result, _ = generate_platform_strategies(
        grounding_context=grounding_context,
        brand_positioning_summary=brand_intel.model_dump(),
        personas_summary=[p.model_dump() for p in personas_result.personas],
    )

    current_max_version = db.execute(
        select(func.coalesce(func.max(MarketingStrategy.version), 0)).where(
            MarketingStrategy.business_id == business.id
        )
    ).scalar_one()

    strategy = MarketingStrategy(
        business_id=business.id,
        version=int(current_max_version) + 1,
        status="completed",
        current_stage="completed",
        progress_pct=100,
        generation_mode="live_ai",
        model_name=model_name,
        brand_positioning_json={
            "brand_intelligence": brand_intel.model_dump(),
            "swot_analysis": swot.model_dump(),
            "marketing_gaps": gaps.model_dump(),
        },
        opportunities_json={
            "personas": [p.model_dump() for p in personas_result.personas],
            "opportunities": [o.model_dump() for o in opportunities_result.opportunities],
        },
        platform_strategies_json=platform_result.model_dump(),
        completed_at=datetime.now(timezone.utc),
    )
    db.add(strategy)

    # Also persist CustomerPersona relational rows for downstream modules
    for p in personas_result.personas:
        db.add(
            CustomerPersona(
                business_id=business.id,
                name=p.persona_name,
                role_title=p.occupation,
                demographics_json={
                    "age_range": p.age_range,
                    "location": p.location,
                    "demographics": p.demographics,
                    "interests": p.interests,
                    "online_behaviour": p.online_behaviour,
                    "hypothesis_note": p.hypothesis_note,
                },
                goals_json=p.needs,
                pain_points_json=p.pain_points,
                objections_json=p.purchase_decision_factors,
                preferred_channels_json=p.preferred_platforms,
                messaging_angle=" | ".join(p.suitable_marketing_messages[:2]),
                data_provenance="ai_hypothesis",
            )
        )

    db.commit()
    db.refresh(strategy)
    return _build_bundle_response(business, strategy)


@router.get("/{business_id}", response_model=StrategyBundleResponse)
@router.get("/{business_id}/latest", response_model=StrategyBundleResponse)
def get_latest_strategy(
    business_id: UUID,
    db: Session = Depends(get_db),
) -> StrategyBundleResponse:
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
    if strategy is None:
        raise AppException(
            "No marketing strategy generated for this business yet.",
            status_code=404,
            code="STRATEGY_NOT_FOUND",
        )
    return _build_bundle_response(business, strategy)
