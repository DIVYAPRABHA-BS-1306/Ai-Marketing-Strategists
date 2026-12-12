from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.business import Business
from app.models.user import User
from app.schemas.strategies import (
    BrandIntelligenceSchema,
    CustomerPersonaSchema,
    FacebookStrategySchema,
    GapItemSchema,
    GoogleStrategySchema,
    InstagramStrategySchema,
    LinkedInStrategySchema,
    MarketingGapAnalysisSchema,
    MarketingOpportunitySchema,
    MultiPlatformStrategySchema,
    OpportunityListSchema,
    PersonaListSchema,
    SwotAnalysisSchema,
    SwotItemSchema,
)


def test_generate_and_fetch_latest_strategy(tmp_path) -> None:
    db_path = tmp_path / "phase5_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user = User(email="strat@test.local", full_name="Strategist", hashed_password=hash_password("pass"))
    db.add(user)
    db.flush()
    biz = Business(
        user_id=user.id,
        name="NovaFlow Cloud",
        website_url="https://novaflow.example.com",
        industry="B2B Workflow SaaS",
        target_region="North America",
        monthly_budget=5000.0,
        currency="USD",
        primary_goal="Grow demos",
    )
    db.add(biz)
    db.commit()
    db.refresh(biz)
    biz_id = biz.id
    db.close()

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    fake_brand = BrandIntelligenceSchema(
        brand_positioning="48-hour ops automation",
        unique_selling_proposition="No-code governance",
        core_value_proposition="Launch workflows without IT bottlenecks",
        brand_personality=["Analytical", "Pragmatic"],
        brand_messaging="Ship workflows in days, not quarters.",
        differentiation_strategy="Faster setup than enterprise BPM suites",
        evidence_citations=["Homepage H1", "RivalOps slow onboarding weakness"],
    )
    fake_swot = SwotAnalysisSchema(
        strengths=[SwotItemSchema(point="Fast setup", evidence_source="Homepage CTA", strategic_implication="Highlight in ads")],
        weaknesses=[SwotItemSchema(point="No sandbox", evidence_source="Website audit", strategic_implication="Add preview")],
        opportunities=[SwotItemSchema(point="Rival pricing opacity", evidence_source="Competitor audit", strategic_implication="Publish pricing")],
        threats=[SwotItemSchema(point="Enterprise incumbents", evidence_source="RivalOps", strategic_implication="Target mid-market")],
    )
    gap_item = GapItemSchema(gap="Missing YouTube walkthroughs", evidence_source="Social audit", recommended_fix="Publish 2 videos/mo")
    fake_gaps = MarketingGapAnalysisSchema(
        missing_marketing_channels=[gap_item],
        weak_brand_messaging=[gap_item],
        content_gaps=[gap_item],
        seo_gaps=[gap_item],
        audience_engagement_opportunities=[gap_item],
        conversion_improvement_opportunities=[gap_item],
    )
    persona = CustomerPersonaSchema(
        persona_name="Maya Lin",
        age_range="32-44",
        occupation="VP of RevOps",
        location="North America",
        demographics="Mid-market SaaS",
        interests=["RevOps", "Automation"],
        pain_points=["Engineering bottlenecks"],
        needs=["Fast approvals"],
        buying_motivations=["Time savings"],
        online_behaviour=["LinkedIn"],
        preferred_platforms=["LinkedIn", "Google Search"],
        purchase_decision_factors=["Security", "Speed"],
        suitable_marketing_messages=["Ship quote-to-cash this week"],
    )
    fake_personas = PersonaListSchema(personas=[persona, persona, persona])
    opp = MarketingOpportunitySchema(
        opportunity_title="Comparison Pages",
        description="Launch rival comparison pages",
        business_impact_score=90,
        business_impact="High",
        estimated_effort_score=35,
        estimated_effort="Low",
        priority="P0 Critical",
        reasoning="High commercial intent",
        recommended_next_action="Publish 2 pages",
        evidence_source="Competitor SEO gap",
    )
    fake_opps = OpportunityListSchema(opportunities=[opp, opp, opp])
    fake_platforms = MultiPlatformStrategySchema(
        instagram=InstagramStrategySchema(
            platform="Instagram",
            priority_share_pct=20,
            objective="Visual discovery",
            target_persona="Maya Lin",
            recommended_content_formats=["Reels", "Carousels"],
            messaging_direction="Visual workflow speed",
            campaign_ideas=["60s Teardown"],
            cta="Link in bio",
            suggested_posting_frequency="4x/week",
            kpis=["Saves"],
            reasoning="Visual hook",
            marketing_objectives=["Recall"],
            target_audience="Ops Managers",
            content_pillars=["Teardowns"],
            reels_strategy="25s demos",
            carousel_strategy="6-slide flows",
            stories_strategy="Polls",
            engagement_strategy="Keyword DM",
            hashtag_suggestions=["#RevOps"],
            cta_recommendations=["Save this"],
        ),
        facebook=FacebookStrategySchema(
            platform="Facebook",
            priority_share_pct=15,
            objective="Retargeting",
            target_persona="Maya Lin",
            recommended_content_formats=["Video Ads"],
            messaging_direction="Hours saved",
            campaign_ideas=["Case study retargeting"],
            cta="Download guide",
            suggested_posting_frequency="3x/week",
            kpis=["CTR"],
            reasoning="Retargeting efficiency",
            marketing_objectives=["Lead capture"],
            audience_segments=["Site visitors"],
            community_building_strategy="Peer Q&A",
            post_strategy="Case snippets",
            video_strategy="45s testimonials",
            facebook_ads_recommendations=["Lead form ads"],
            lead_generation_strategy="Template PDF",
        ),
        linkedin=LinkedInStrategySchema(
            platform="LinkedIn",
            priority_share_pct=35,
            objective="B2B pipeline",
            target_persona="Maya Lin",
            recommended_content_formats=["Document Carousels"],
            messaging_direction="Audit-ready governance",
            campaign_ideas=["Benchmark report"],
            cta="Book walkthrough",
            suggested_posting_frequency="4x/week",
            kpis=["Demo assists"],
            reasoning="Primary B2B buyer channel",
            b2b_audience_strategy="VP RevOps",
            thought_leadership_topics=["No-code ops"],
            professional_content_pillars=["Governance"],
            company_page_strategy="Release notes",
            lead_generation_strategy="Document ads",
            employer_branding_opportunities=["Eng stories"],
        ),
        google=GoogleStrategySchema(
            platform="Google",
            priority_share_pct=30,
            objective="Capture BOFU search",
            target_persona="Active Evaluators",
            recommended_content_formats=["Search Ads"],
            messaging_direction="48-hour setup vs legacy",
            campaign_ideas=["Rival alternatives"],
            cta="Try sandbox",
            suggested_posting_frequency="Continuous",
            kpis=["Demo CVR"],
            reasoning="High-intent searchers",
            google_search_ads_strategy="Exact/phrase match",
            search_intent_targeting=["Commercial"],
            google_business_profile_recommendations="Corporate verification",
            search_campaign_themes=["Approval automation"],
            landing_page_recommendations=["Comparison table"],
            conversion_focused_keyword_groups=["approval workflow software"],
        ),
    )

    try:
        client = TestClient(fastapi_app)
        with (
            patch("app.api.routes.strategies.generate_brand_intelligence", return_value=(fake_brand, "gemini-2.5-flash")),
            patch("app.api.routes.strategies.generate_swot_analysis", return_value=(fake_swot, "gemini-2.5-flash")),
            patch("app.api.routes.strategies.generate_marketing_gap_analysis", return_value=(fake_gaps, "gemini-2.5-flash")),
            patch("app.api.routes.strategies.generate_customer_personas", return_value=(fake_personas, "gemini-2.5-flash")),
            patch("app.api.routes.strategies.generate_marketing_opportunities", return_value=(fake_opps, "gemini-2.5-flash")),
            patch("app.api.routes.strategies.generate_platform_strategies", return_value=(fake_platforms, "gemini-2.5-flash")),
        ):
            res = client.post("/api/strategies/generate", json={"business_id": str(biz_id)})
            assert res.status_code == 200
            body = res.json()
            assert body["version"] == 1
            assert len(body["personas"]) == 3
            assert body["personas"][0]["hypothesis_note"].startswith("AI-generated hypothesis")
            assert body["opportunities"][0]["priority"] == "P0 Critical"
            assert body["platform_strategies"]["instagram"]["platform"] == "Instagram"
            assert body["platform_strategies"]["google"]["platform"] == "Google"

        latest = client.get(f"/api/strategies/{biz_id}")
        assert latest.status_code == 200
        assert latest.json()["brand_intelligence"]["brand_positioning"] == "48-hour ops automation"
        assert latest.json()["platform_strategies"]["linkedin"]["priority_share_pct"] == 35
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
