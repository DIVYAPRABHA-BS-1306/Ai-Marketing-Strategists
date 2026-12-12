from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app as fastapi_app
from app.schemas.competitive_intelligence import (
    AnalyzedBusinessSummary,
    AudienceOverlapSchema,
    CompetitiveAdvantagesSchema,
    CompetitiveGapBundleSchema,
    ContentGapComparisonSchema,
    DifferentiatedCampaignIdea,
    DifferentiatedStrategySchema,
    PositioningComparisonSchema,
    PositioningRow,
    SeoGapComparisonSchema,
    UntappedOpportunitySchema,
    VerifiedBusinessProfile,
)


def _mock_summary(label: str, name: str, url: str) -> tuple[AnalyzedBusinessSummary, dict]:
    summary = AnalyzedBusinessSummary(
        label=label,
        business_name=name,
        industry="B2B Workflow SaaS",
        value_proposition=f"{name} value proposition",
        brand_positioning=f"{name} positioning",
        usps=[f"{name} speed"],
        products_and_services=[f"{name} Platform"],
        verified_facts=VerifiedBusinessProfile(
            source_url=url,
            page_title=name,
            meta_description=f"{name} description",
            pricing_info="Not available",
            ctas=["Book Demo"],
            headings_sample=[f"H1: {name}"],
            extraction_method="httpx_bs4",
        ),
    )
    return summary, {"label": label, "summary": summary.model_dump()}


def test_two_business_compare_and_differentiated_strategy() -> None:
    client = TestClient(fastapi_app)

    sum_a, ctx_a = _mock_summary("Business A", "NovaFlow", "https://novaflow.example.com")
    sum_b, ctx_b = _mock_summary("Business B", "FlowGrid", "https://flowgrid.example.com")

    pos = PositioningComparisonSchema(
        matrix=[
            PositioningRow(
                dimension=dim,
                business_a="48h no-code",
                business_b="Enterprise IT",
                key_difference="Speed vs enterprise governance",
            )
            for dim in (
                "Brand Positioning",
                "Value Proposition",
                "Unique Selling Proposition (USP)",
                "Pricing Differences",
                "Product & Service Differentiation",
                "Brand Messaging",
            )
        ],
        competitive_advantages=CompetitiveAdvantagesSchema(
            business_a_strengths=["Fast setup"],
            business_b_strengths=["Enterprise compliance"],
            differentiating_factors=["No-code vs IT"],
            market_positioning_opportunities=["Mid-market RevOps"],
        ),
    )
    gaps = CompetitiveGapBundleSchema(
        content_gaps=ContentGapComparisonSchema(
            business_a_themes=["RevOps"],
            business_b_themes=["Enterprise IT"],
            shared_topics=["Approvals"],
            missing_topics=["Interactive ROI"],
            untapped_content_opportunities=["Live sandbox walkthroughs"],
            platform_specific_differences=["LinkedIn vs whitepapers"],
        ),
        seo_gaps=SeoGapComparisonSchema(
            shared_keyword_opportunities=["workflow automation"],
            unique_keyword_themes=["no-code revops"],
            missing_keyword_clusters=["mid-market procurement"],
            search_intent_opportunities=["comparison pages"],
            missing_landing_pages=["/compare/novaflow-vs-flowgrid"],
            content_topic_opportunities=["48h migration guide"],
        ),
        untapped_opportunities=[
            UntappedOpportunitySchema(
                title=f"Untapped Opp {i}",
                description="Self-serve sandbox",
                why_neither_addresses="Both gate behind sales calls",
                recommended_angle="90-sec interactive preview",
            )
            for i in range(3)
        ],
    )
    overlap = AudienceOverlapSchema(
        shared_audience_segments=["Mid-market Ops"],
        business_a_unique_segments=["RevOps Teams"],
        business_b_unique_segments=["Fortune 500 IT"],
        different_pain_points=["Setup speed vs compliance"],
        different_purchasing_motivations=["Agility vs risk reduction"],
        underserved_audiences=["Finance Ops at 100-300 person firms"],
        business_a_unique_pct=35,
        shared_pct=30,
        business_b_unique_pct=35,
    )
    diff_strat = DifferentiatedStrategySchema(
        target_business_name="NovaFlow",
        unique_positioning="48-hour governed RevOps automation",
        underserved_segments_targeted=["Finance Ops"],
        original_content_themes=["90-second workflow teardowns"],
        new_seo_opportunities=["flowgrid alternative for revops"],
        differentiated_campaigns=[
            DifferentiatedCampaignIdea(
                campaign_name="Sandbox First",
                platform="LinkedIn",
                target_segment="Finance Ops",
                core_angle="Try before booking a call",
                cta="Launch Sandbox",
            )
        ],
        actionable_recommendations=["Publish interactive sandbox above the fold"],
    )

    with (
        patch(
            "app.api.routes.competitive_intelligence.analyze_single_business_for_comparison",
            side_effect=[(sum_a, ctx_a), (sum_b, ctx_b)],
        ),
        patch("app.api.routes.competitive_intelligence.compare_positioning", return_value=pos),
        patch("app.api.routes.competitive_intelligence.analyze_competitive_gaps", return_value=gaps),
        patch("app.api.routes.competitive_intelligence.analyze_audience_overlap", return_value=overlap),
        patch(
            "app.api.routes.competitive_intelligence.generate_differentiated_strategy",
            return_value=diff_strat,
        ),
    ):
        res = client.post(
            "/api/competitive-intelligence/compare",
            json={
                "business_a_url": "https://novaflow.example.com",
                "business_b_url": "https://flowgrid.example.com",
                "industry": "B2B Workflow SaaS",
                "target_market": "North America",
            },
        )
        assert res.status_code == 200
        comp_data = res.json()
        assert comp_data["business_a"]["business_name"] == "NovaFlow"
        assert comp_data["business_b"]["business_name"] == "FlowGrid"
        assert "hypothesis" in comp_data["audience_overlap"]["hypothesis_disclaimer"].lower()

        strat_res = client.post(
            "/api/competitive-intelligence/generate-strategy",
            json={"selected_business": "business_a", "comparison_context": comp_data},
        )
        assert strat_res.status_code == 200
        assert strat_res.json()["target_business_name"] == "NovaFlow"
