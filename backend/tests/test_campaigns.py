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
from app.schemas.campaigns import (
    CampaignAISynthesisSchema,
    CampaignTimelinePhaseSchema,
    KpiFrameworkItemSchema,
    PlannedCampaignSchema,
    PlatformShareHint,
)


def test_campaign_plan_and_get_with_custom_weights(tmp_path) -> None:
    db_path = tmp_path / "phase9_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user = User(email="cmp@test.local", full_name="Campaign Lead", hashed_password=hash_password("pass"))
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
        primary_goal="Lead generation",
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

    fake_ai = CampaignAISynthesisSchema(
        campaigns=[
            PlannedCampaignSchema(
                campaign_name=f"{plat} Growth Push",
                objective="Lead generation",
                target_audience="RevOps & Finance",
                audience_segment="Mid-market SaaS",
                platform=plat,
                campaign_message="Launch workflows in 48h",
                creative_concept="Before/after flow card",
                cta="Book walkthrough",
                duration_days=30,
                recommended_budget=1000.0,
                funnel_stage="MOFU",
                timeline_phase="Weeks 1-4",
                success_kpis=["CTR", "Landing Page Demo CVR"],
            )
            for plat in ("Instagram", "Facebook", "LinkedIn", "Google")
        ],
        platform_allocations=[
            PlatformShareHint(platform="Instagram", share_pct=20, rationale="Visual discovery"),
            PlatformShareHint(platform="Facebook", share_pct=10, rationale="Retargeting"),
            PlatformShareHint(platform="LinkedIn", share_pct=40, rationale="B2B pipeline"),
            PlatformShareHint(platform="Google", share_pct=30, rationale="High-intent search"),
        ],
        campaign_timeline=[
            CampaignTimelinePhaseSchema(phase="Week 1", focus="Setup", key_actions=["Launch pixels"]),
            CampaignTimelinePhaseSchema(phase="Week 2", focus="Testing", key_actions=["Test hooks"]),
            CampaignTimelinePhaseSchema(phase="Weeks 3-4", focus="Scale", key_actions=["Shift to winners"]),
        ],
        expected_kpi_framework=[
            KpiFrameworkItemSchema(funnel_stage="TOFU", primary_metrics=["Reach", "CTR"], measurement_note="Directional"),
            KpiFrameworkItemSchema(funnel_stage="MOFU", primary_metrics=["Engagement", "Saves"], measurement_note="Directional"),
            KpiFrameworkItemSchema(funnel_stage="BOFU", primary_metrics=["Demo Requests"], measurement_note="Directional"),
        ],
        allocation_assumptions=["Assumes landing page tracking is active."],
    )

    try:
        client = TestClient(fastapi_app)
        with patch(
            "app.campaigns.campaign_planner.run_gemini_structured_task",
            return_value=(fake_ai, "gemini-2.5-flash"),
        ):
            res = client.post(
                "/api/campaigns/plan",
                json={
                    "business_id": str(biz_id),
                    "selected_objectives": ["Lead generation", "Website traffic"],
                    "total_budget": 10000,
                    "duration_days": 40,
                    "target_geography": "United States",
                    "currency": "USD",
                    "custom_platform_weights": {
                        "Instagram": 10,
                        "Facebook": 10,
                        "LinkedIn": 40,
                        "Google": 40,
                    },
                },
            )
            assert res.status_code == 200
            body = res.json()
            assert body["total_budget"] == 10000
            assert len(body["budget_allocations"]) == 4
            linkedin = next(a for a in body["budget_allocations"] if a["platform"] == "LinkedIn")
            assert linkedin["share_pct"] == 40.0
            assert linkedin["allocated_budget"] == 4000.0
            assert linkedin["daily_spend_estimate"] == 100.0
            assert len(body["budget_scenarios"]) == 3
            assert "do not guarantee" in body["disclaimer"].lower()

        fetched = client.get(f"/api/campaigns/{biz_id}")
        assert fetched.status_code == 200
        assert fetched.json()["target_geography"] == "United States"
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
