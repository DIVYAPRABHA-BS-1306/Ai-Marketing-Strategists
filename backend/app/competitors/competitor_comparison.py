from app.models.business import Business
from app.models.competitor import Competitor


def build_competitor_comparison(business: Business, competitors: list[Competitor]) -> dict:
    """Build side-by-side comparison matrix, positioning chart points, and gap summary."""
    positioning_points = [
        {
            "name": business.name,
            "role": "primary_business",
            "price_tier_score": 55,
            "feature_depth_score": 70,
            "threat_score": 0,
        }
    ]

    comparison_rows = []
    aggregated_gaps: list[str] = []
    aggregated_seo_opportunities: list[str] = []

    for comp in competitors:
        details = comp.details_json or {}
        verified = details.get("verified_facts", {})
        ai = details.get("ai_inference", {})

        price_tier = int(ai.get("price_tier_score", 50))
        feature_depth = int(ai.get("feature_depth_score", 50))
        positioning_points.append(
            {
                "name": comp.name,
                "role": "competitor",
                "price_tier_score": price_tier,
                "feature_depth_score": feature_depth,
                "threat_score": comp.threat_score,
            }
        )

        for gap in ai.get("marketing_gaps", []):
            if gap and gap not in aggregated_gaps:
                aggregated_gaps.append(gap)
        for seo_opp in ai.get("seo_opportunities", []):
            if seo_opp and seo_opp not in aggregated_seo_opportunities:
                aggregated_seo_opportunities.append(seo_opp)

        comparison_rows.append(
            {
                "id": str(comp.id),
                "name": comp.name,
                "website_url": comp.website_url,
                "positioning": comp.positioning,
                "value_proposition": ai.get("value_proposition", "Not available"),
                "pricing_available": verified.get("pricing_available", "Not available"),
                "threat_score": comp.threat_score,
                "top_strength": (comp.strengths_json or ["Not available"])[0],
                "top_weakness": (comp.weaknesses_json or ["Not available"])[0],
                "differentiation_gap": comp.differentiation_gap,
                "analyzed_at": verified.get("scraped_at", comp.created_at.isoformat()),
            }
        )

    return {
        "business_id": str(business.id),
        "business_name": business.name,
        "competitor_count": len(competitors),
        "positioning_chart": positioning_points,
        "comparison_matrix": comparison_rows,
        "marketing_gap_summary": aggregated_gaps[:10],
        "seo_opportunity_summary": aggregated_seo_opportunities[:10],
    }
