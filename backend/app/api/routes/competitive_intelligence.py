from fastapi import APIRouter

from app.competitors.audience_overlap_analyzer import analyze_audience_overlap
from app.competitors.competitive_gap_analyzer import analyze_competitive_gaps
from app.competitors.differentiated_strategy_generator import generate_differentiated_strategy
from app.competitors.dual_business_analyzer import analyze_single_business_for_comparison
from app.competitors.positioning_comparator import compare_positioning
from app.schemas.competitive_intelligence import (
    DifferentiatedStrategyRequest,
    DifferentiatedStrategySchema,
    DualCompareRequest,
    DualCompareResponse,
)

router = APIRouter(prefix="/api/competitive-intelligence", tags=["Two-Business Comparison"])


@router.post("/compare", response_model=DualCompareResponse)
def compare_two_businesses(payload: DualCompareRequest) -> DualCompareResponse:
    summary_a, ctx_a = analyze_single_business_for_comparison(payload.business_a_url, "Business A")
    summary_b, ctx_b = analyze_single_business_for_comparison(payload.business_b_url, "Business B")

    positioning = compare_positioning(ctx_a, ctx_b, payload.industry, payload.target_market)
    gaps_bundle = analyze_competitive_gaps(ctx_a, ctx_b, payload.industry, payload.target_market)
    audience = analyze_audience_overlap(ctx_a, ctx_b, payload.industry, payload.target_market)

    return DualCompareResponse(
        industry=payload.industry,
        target_market=payload.target_market,
        business_a=summary_a,
        business_b=summary_b,
        positioning_comparison=positioning,
        content_gaps=gaps_bundle.content_gaps,
        seo_gaps=gaps_bundle.seo_gaps,
        audience_overlap=audience,
        untapped_opportunities=gaps_bundle.untapped_opportunities,
    )


@router.post("/generate-strategy", response_model=DifferentiatedStrategySchema)
def generate_business_differentiated_strategy(
    payload: DifferentiatedStrategyRequest,
) -> DifferentiatedStrategySchema:
    return generate_differentiated_strategy(
        selected_business=payload.selected_business,
        comparison=payload.comparison_context,
    )
