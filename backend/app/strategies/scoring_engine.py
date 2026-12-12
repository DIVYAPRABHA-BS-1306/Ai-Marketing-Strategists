from dataclasses import dataclass

from app.models.business import Business
from app.models.campaign import Campaign
from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation


@dataclass(frozen=True)
class DeterministicCriterionScore:
    criterion: str
    score: float
    max_score: float
    deterministic_notes: str

    @property
    def pct(self) -> float:
        return round((self.score / self.max_score) * 100.0, 1) if self.max_score > 0 else 0.0


def compute_deterministic_scores(
    business: Business,
    strategy: MarketingStrategy,
    competitors: list[Competitor],
    personas: list[CustomerPersona],
    content_items: list[ContentCalendarItem],
    seo_items: list[SEORecommendation],
    campaigns: list[Campaign],
) -> tuple[float, list[DeterministicCriterionScore]]:
    """Apply deterministic 100-point rubric rules across all strategy artifacts."""
    pos_json = strategy.brand_positioning_json or {}
    opp_json = strategy.opportunities_json or {}
    plat_json = strategy.platform_strategies_json or {}
    brand_intel = pos_json.get("brand_intelligence", {})
    seo_intel = pos_json.get("seo_intelligence", {})
    campaign_plan = pos_json.get("campaign_plan", {})

    # 1. Audience Alignment (20 pts)
    persona_count = len(personas) or len(opp_json.get("personas", []))
    aud_score = 0.0
    if persona_count >= 3:
        aud_score += 10.0
    elif persona_count >= 1:
        aud_score += 5.0
    if content_items and any(c.target_persona_name for c in content_items):
        aud_score += 5.0
    if campaigns and any(c.objective for c in campaigns):
        aud_score += 5.0
    aud_notes = f"{persona_count} persona(s) defined; content/campaign alignment checked."

    # 2. Brand Positioning (15 pts)
    brand_fields = [
        brand_intel.get("brand_positioning"),
        brand_intel.get("unique_selling_proposition"),
        brand_intel.get("core_value_proposition"),
        brand_intel.get("differentiation_strategy"),
    ]
    present_brand = sum(1 for f in brand_fields if f and str(f).strip())
    citations = len(brand_intel.get("evidence_citations", []))
    brand_score = round((present_brand / 4.0) * 12.0 + (3.0 if citations >= 2 else 1.5 if citations == 1 else 0.0), 1)
    brand_notes = f"{present_brand}/4 core brand positioning fields present; {citations} evidence citation(s)."

    # 3. Competitor Differentiation (15 pts)
    comp_count = len(competitors)
    comp_score = 10.0 if comp_count >= 2 else 6.0 if comp_count == 1 else 0.0
    if pos_json.get("swot_analysis") and pos_json.get("marketing_gaps"):
        comp_score += 5.0
    comp_notes = f"{comp_count} analyzed competitor(s); SWOT & gap analysis {'present' if pos_json.get('swot_analysis') else 'missing'}."

    # 4. Content Quality (15 pts)
    cal_count = len(content_items)
    unique_titles = len({c.topic.strip().lower() for c in content_items if c.topic.strip()})
    uniq_ratio = (unique_titles / cal_count) if cal_count > 0 else 0.0
    content_score = 0.0
    if cal_count >= 30:
        content_score += 8.0
    elif cal_count > 0:
        content_score += round((cal_count / 30.0) * 8.0, 1)
    content_score += round(uniq_ratio * 4.0, 1)
    if cal_count > 0 and all(c.cta.strip() for c in content_items):
        content_score += 3.0
    content_notes = f"{cal_count}/30 calendar items; {unique_titles} unique topics."

    # 5. SEO Opportunity (10 pts)
    kw_count = len(seo_items)
    intents = {k.search_intent for k in seo_items}
    seo_score = 0.0
    if kw_count >= 10:
        seo_score += 5.0
    elif kw_count > 0:
        seo_score += 2.5
    if len(intents) >= 2:
        seo_score += 2.5
    if seo_intel.get("action_plan"):
        seo_score += 2.5
    seo_notes = f"{kw_count} SEO keywords across {len(intents)} intent(s)."

    # 6. Platform Relevance (10 pts)
    platforms_present = [p for p in ("instagram", "facebook", "linkedin", "google") if p in plat_json]
    plat_score = round((len(platforms_present) / 4.0) * 10.0, 1)
    plat_notes = f"{len(platforms_present)}/4 differentiated platform playbooks configured."

    # 7. Budget Feasibility (10 pts)
    budget_ok = business.monthly_budget > 0 or bool(campaign_plan.get("total_budget", 0) > 0)
    allocs = campaign_plan.get("budget_allocations", [])
    budget_score = 5.0 if budget_ok else 0.0
    if allocs and abs(sum(a.get("share_pct", 0) for a in allocs) - 100.0) <= 1.0:
        budget_score += 5.0
    elif campaigns:
        budget_score += 3.0
    budget_notes = f"Configured budget: {business.currency} {business.monthly_budget:,.2f}; {len(allocs)} channel allocations."

    # 8. KPI Measurability (5 pts)
    has_platform_kpis = any(bool((plat_json.get(p) or {}).get("kpis")) for p in platforms_present)
    has_campaign_kpis = any(bool((c.estimated_kpis_json or {}).get("success_kpis")) for c in campaigns)
    kpi_score = (2.5 if has_platform_kpis else 0.0) + (2.5 if has_campaign_kpis else 0.0)
    kpi_notes = f"Platform KPIs: {'Yes' if has_platform_kpis else 'No'}; Campaign KPIs: {'Yes' if has_campaign_kpis else 'No'}."

    criteria = [
        DeterministicCriterionScore("Audience Alignment", aud_score, 20.0, aud_notes),
        DeterministicCriterionScore("Brand Positioning", brand_score, 15.0, brand_notes),
        DeterministicCriterionScore("Competitor Differentiation", comp_score, 15.0, comp_notes),
        DeterministicCriterionScore("Content Quality", content_score, 15.0, content_notes),
        DeterministicCriterionScore("SEO Opportunity", seo_score, 10.0, seo_notes),
        DeterministicCriterionScore("Platform Relevance", plat_score, 10.0, plat_notes),
        DeterministicCriterionScore("Budget Feasibility", budget_score, 10.0, budget_notes),
        DeterministicCriterionScore("KPI Measurability", kpi_score, 5.0, kpi_notes),
    ]
    overall = round(sum(c.score for c in criteria), 1)
    return overall, criteria
