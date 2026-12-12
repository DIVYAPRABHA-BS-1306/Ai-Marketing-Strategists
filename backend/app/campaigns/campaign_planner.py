from app.schemas.campaigns import (
    BudgetScenarioSchema,
    CampaignAISynthesisSchema,
    CampaignPlanRequest,
    CampaignPlanResponse,
    PlatformBudgetAllocationSchema,
)
from app.strategies.context_builder import run_gemini_structured_task

PLATFORMS = ("Instagram", "Facebook", "LinkedIn", "Google")


def _normalize_weights(
    raw_shares: dict[str, float],
    custom_weights: dict[str, float] | None,
) -> dict[str, float]:
    source = custom_weights if custom_weights else raw_shares
    cleaned: dict[str, float] = {}
    for plat in PLATFORMS:
        val = float(source.get(plat, 25.0))
        cleaned[plat] = max(0.0, val)
    total = sum(cleaned.values())
    if total <= 0:
        return {plat: 25.0 for plat in PLATFORMS}
    return {plat: round((val / total) * 100.0, 1) for plat, val in cleaned.items()}


def generate_campaign_plan(
    grounding_context: dict,
    personas: list[dict],
    platform_strategies: dict,
    request: CampaignPlanRequest,
    business_name: str,
) -> tuple[CampaignPlanResponse, str]:
    """Generate a configurable multi-platform campaign and budget plan via Gemini."""
    enriched = {
        **grounding_context,
        "personas": personas,
        "platform_strategies": platform_strategies,
        "campaign_inputs": {
            "selected_objectives": request.selected_objectives,
            "total_budget": request.total_budget,
            "currency": request.currency,
            "duration_days": request.duration_days,
            "target_geography": request.target_geography,
            "custom_platform_weights": request.custom_platform_weights,
        },
    }

    instruction = (
        "You are a Performance Marketing & Media Planning Director.\n"
        "Generate an actionable campaign plan across Instagram, Facebook, LinkedIn, and Google.\n"
        "REQUIREMENTS:\n"
        "1. Create 4 to 6 campaigns aligned with selected_objectives, personas, and platform_strategies.\n"
        "2. Populate platform_allocations with 4 entries for 'Instagram', 'Facebook', 'LinkedIn', and 'Google' "
        "where share_pct sums to 100 and rationale explains WHY each platform receives its budget share.\n"
        "3. Provide campaign_timeline (3-4 phases), expected_kpi_framework, and allocation_assumptions.\n"
        "STRICT HONESTY RULES:\n"
        "- Do NOT guarantee conversions, impressions, clicks, or revenue.\n"
        "- Do NOT invent historical campaign performance.\n"
        "- Frame all KPIs as directional planning metrics to be calibrated during live testing."
    )

    ai_plan, model_name = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=enriched,
        response_schema=CampaignAISynthesisSchema,
        error_code="CAMPAIGN_PLANNING_FAILED",
    )

    raw_shares = {item.platform: item.share_pct for item in ai_plan.platform_allocations}
    raw_rationales = {item.platform: item.rationale for item in ai_plan.platform_allocations}
    normalized = _normalize_weights(raw_shares, request.custom_platform_weights)
    allocations: list[PlatformBudgetAllocationSchema] = []
    platform_budget_map: dict[str, float] = {}

    for plat in PLATFORMS:
        share = normalized[plat]
        budget = round((share / 100.0) * request.total_budget, 2)
        daily = round(budget / request.duration_days, 2)
        platform_budget_map[plat] = budget
        allocations.append(
            PlatformBudgetAllocationSchema(
                platform=plat,
                share_pct=share,
                allocated_budget=budget,
                daily_spend_estimate=daily,
                allocation_rationale=raw_rationales.get(
                    plat, f"Allocated {share}% based on audience-channel fit."
                ),
            )
        )

    # Align campaign budgets cleanly to the configured total_budget
    campaign_counts: dict[str, int] = {}
    for c in ai_plan.campaigns:
        p = c.platform if c.platform in platform_budget_map else "Google"
        campaign_counts[p] = campaign_counts.get(p, 0) + 1
    for c in ai_plan.campaigns:
        p = c.platform if c.platform in platform_budget_map else "Google"
        c.duration_days = request.duration_days
        c.recommended_budget = round(platform_budget_map[p] / max(1, campaign_counts[p]), 2)

    scenarios = [
        BudgetScenarioSchema(
            tier="Low",
            total_budget=round(request.total_budget * 0.6, 2),
            daily_spend_estimate=round((request.total_budget * 0.6) / request.duration_days, 2),
            recommended_focus="Concentrate on highest-intent search & retargeting only.",
            directional_kpi_outlook="Slower learning velocity; prioritize BOFU efficiency over broad reach.",
        ),
        BudgetScenarioSchema(
            tier="Medium",
            total_budget=round(request.total_budget, 2),
            daily_spend_estimate=round(request.total_budget / request.duration_days, 2),
            recommended_focus="Balanced full-funnel execution across primary & secondary channels.",
            directional_kpi_outlook="Sufficient volume for A/B creative testing and steady pipeline pacing.",
        ),
        BudgetScenarioSchema(
            tier="High",
            total_budget=round(request.total_budget * 1.6, 2),
            daily_spend_estimate=round((request.total_budget * 1.6) / request.duration_days, 2),
            recommended_focus="Expand top-of-funnel awareness + multi-variant retargeting.",
            directional_kpi_outlook="Faster statistical signal across platforms; monitor marginal CPA closely.",
        ),
    ]

    response = CampaignPlanResponse(
        business_id=request.business_id,
        business_name=business_name,
        total_budget=request.total_budget,
        duration_days=request.duration_days,
        target_geography=request.target_geography,
        currency=request.currency,
        disclaimer=(
            "All budget splits, daily spend estimates, and KPI frameworks are planning projections "
            "and do not guarantee conversions, impressions, or revenue."
        ),
        campaigns=ai_plan.campaigns,
        budget_allocations=allocations,
        budget_scenarios=scenarios,
        campaign_timeline=ai_plan.campaign_timeline,
        expected_kpi_framework=ai_plan.expected_kpi_framework,
        allocation_assumptions=ai_plan.allocation_assumptions,
    )
    return response, model_name
