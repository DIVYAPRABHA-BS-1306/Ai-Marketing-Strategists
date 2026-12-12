from app.models.business import Business
from app.models.campaign import Campaign
from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.schemas.evaluation import (
    CriterionEvaluationSchema,
    EvaluationQualitativeSchema,
)
from app.strategies.context_builder import run_gemini_structured_task
from app.strategies.scoring_engine import compute_deterministic_scores

EVALUATION_DISCLAIMER = (
    "This score is an internal quality and completeness assessment based on the defined 100-point rubric; "
    "it is not a prediction of business, traffic, or revenue success."
)


def evaluate_marketing_strategy(
    business: Business,
    strategy: MarketingStrategy,
    competitors: list[Competitor],
    personas: list[CustomerPersona],
    content_items: list[ContentCalendarItem],
    seo_items: list[SEORecommendation],
    campaigns: list[Campaign],
) -> tuple[float, list[CriterionEvaluationSchema], EvaluationQualitativeSchema, str]:
    """Run deterministic 100-point scoring + Gemini qualitative evaluation."""
    overall_score, det_scores = compute_deterministic_scores(
        business=business,
        strategy=strategy,
        competitors=competitors,
        personas=personas,
        content_items=content_items,
        seo_items=seo_items,
        campaigns=campaigns,
    )

    eval_context = {
        "business": {
            "name": business.name,
            "industry": business.industry,
            "primary_goal": business.primary_goal,
            "monthly_budget": business.monthly_budget,
        },
        "deterministic_rubric_scores": [
            {
                "criterion": c.criterion,
                "score": c.score,
                "max_score": c.max_score,
                "pct": c.pct,
                "evidence_notes": c.deterministic_notes,
            }
            for c in det_scores
        ],
        "overall_deterministic_score": overall_score,
        "brand_positioning_present": bool((strategy.brand_positioning_json or {}).get("brand_intelligence")),
        "platform_strategies_present": list((strategy.platform_strategies_json or {}).keys()),
    }

    instruction = (
        "You are a Senior Marketing Strategy Auditor.\n"
        "The deterministic rubric scores have ALREADY been calculated and provided below.\n"
        "Do NOT invent or change the numerical scores.\n"
        "For EACH of the 8 criteria (Audience Alignment, Brand Positioning, Competitor Differentiation, "
        "Content Quality, SEO Opportunity, Platform Relevance, Budget Feasibility, KPI Measurability), "
        "provide: reason, weaknesses, and concrete improvements.\n"
        "Also generate: summary, strategy_strengths, missing_elements, risk_analysis, "
        "improvement_recommendations, and priority_action_list."
    )

    qualitative, model_name = run_gemini_structured_task(
        instruction=instruction,
        grounding_context=eval_context,
        response_schema=EvaluationQualitativeSchema,
        error_code="STRATEGY_EVALUATION_FAILED",
    )

    feedback_map = {f.criterion.lower(): f for f in qualitative.criterion_feedback}
    merged_criteria: list[CriterionEvaluationSchema] = []
    for c in det_scores:
        fb = feedback_map.get(c.criterion.lower())
        merged_criteria.append(
            CriterionEvaluationSchema(
                criterion=c.criterion,
                score=c.score,
                max_score=c.max_score,
                pct=c.pct,
                reason=fb.reason if fb else c.deterministic_notes,
                weaknesses=fb.weaknesses if fb else [],
                improvements=fb.improvements if fb else [],
            )
        )

    return overall_score, merged_criteria, qualitative, model_name
