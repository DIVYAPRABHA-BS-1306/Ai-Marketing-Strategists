from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.analysis.content_extractor import build_cleaned_bundle, extract_page_content
from app.analysis.website_analyzer import WebsiteAIAnalysis
from app.core.config import get_settings
from app.core.rate_limit import RateLimitMiddleware
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.campaign import Campaign
from app.models.competitor import Competitor
from app.models.content_calendar import ContentCalendarItem
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.models.seo_recommendation import SEORecommendation
from app.models.strategy_evaluation import StrategyEvaluation


def test_jwt_auth_register_login_and_me(tmp_path) -> None:
    db_path = tmp_path / "auth_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    try:
        client = TestClient(fastapi_app)
        reg = client.post(
            "/api/auth/register",
            json={
                "email": "alice@example.com",
                "full_name": "Alice Strategist",
                "password": "StrongPassword123!",
            },
        )
        assert reg.status_code == 201
        assert reg.headers.get("X-Content-Type-Options") == "nosniff"
        token = reg.json()["access_token"]

        me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["email"] == "alice@example.com"

        unauth = client.get("/api/auth/me")
        assert unauth.status_code == 401

        login = client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "StrongPassword123!"},
        )
        assert login.status_code == 200
        assert login.json()["token_type"] == "bearer"
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()


def test_rate_limit_middleware_blocks_excess_requests() -> None:
    mini_app = FastAPI()
    mini_app.add_middleware(RateLimitMiddleware, max_requests_per_minute=3)

    @mini_app.get("/ping")
    def ping():
        return {"ok": True}

    client = TestClient(mini_app)
    for _ in range(3):
        assert client.get("/ping").status_code == 200
    blocked = client.get("/ping")
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"


def test_gemini_missing_key_raises_503_honestly(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "gemini_err.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setenv("GEMINI_API_KEY", "")
    get_settings.cache_clear()

    fake_page = extract_page_content(
        "<html><head><title>Acme</title></head><body><h1>Acme</h1></body></html>",
        url="https://acme.example.com",
        extraction_method="httpx_bs4",
        is_homepage=True,
    )
    fake_bundle = build_cleaned_bundle("https://acme.example.com", [fake_page])

    try:
        client = TestClient(fastapi_app)
        with patch("app.api.routes.business.scrape_public_website", return_value=fake_bundle):
            res = client.post("/api/business/analyze", json={"website_url": "https://acme.example.com"})
            assert res.status_code == 503
            assert res.json()["error"]["code"] == "GEMINI_NOT_CONFIGURED"
    finally:
        fastapi_app.dependency_overrides.clear()
        get_settings.cache_clear()
        engine.dispose()


def test_end_to_end_url_analysis_to_pdf_and_csv_exports(tmp_path) -> None:
    db_path = tmp_path / "e2e_reports.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    fake_page = extract_page_content(
        "<html><head><title>NovaFlow Cloud</title></head><body><h1>Workflows</h1></body></html>",
        url="https://novaflow.example.com",
        extraction_method="httpx_bs4",
        is_homepage=True,
    )
    fake_bundle = build_cleaned_bundle("https://novaflow.example.com", [fake_page])
    fake_ai = WebsiteAIAnalysis(
        business_name="NovaFlow Cloud",
        industry="B2B SaaS",
        business_category="Workflow Automation",
        products_and_services=["Approval Builder"],
        target_market="North America",
        likely_customer_segments=["RevOps"],
        brand_positioning="48h deployment",
        unique_selling_propositions=["No-code governance"],
        brand_tone_and_messaging="Pragmatic",
        value_proposition="Launch workflows in 48 hours",
        existing_marketing_strengths=["Clear CTA"],
        potential_marketing_weaknesses=["No sandbox"],
        website_conversion_gaps=["Add interactive preview"],
    )

    try:
        client = TestClient(fastapi_app)
        with (
            patch("app.api.routes.business.scrape_public_website", return_value=fake_bundle),
            patch(
                "app.api.routes.business.analyze_website_with_gemini",
                return_value=(fake_ai, "gemini-2.5-flash"),
            ),
        ):
            analyze_res = client.post(
                "/api/business/analyze", json={"website_url": "https://novaflow.example.com"}
            )
            assert analyze_res.status_code == 200
            biz_id = analyze_res.json()["business"]["id"]

        # Seed rich strategy, competitor, persona, calendar, SEO, campaign, evaluation records
        db = TestingSessionLocal()
        from uuid import UUID

        biz_uuid = UUID(biz_id)
        db.add(
            Competitor(
                business_id=biz_uuid,
                name="RivalOps",
                website_url="https://rival.example.com",
                positioning="Enterprise BPM",
                strengths_json=["Compliance"],
                weaknesses_json=["Slow setup"],
                differentiation_gap="48h vs 6 weeks",
                threat_score=72,
            )
        )
        db.add(
            CustomerPersona(
                business_id=biz_uuid,
                name="Maya Lin",
                role_title="VP RevOps",
                messaging_angle="Ship workflows without IT queues",
            )
        )
        strat = MarketingStrategy(
            business_id=biz_uuid,
            version=1,
            status="completed",
            current_stage="completed",
            progress_pct=100,
            generation_mode="live_ai",
            brand_positioning_json={
                "brand_intelligence": {
                    "brand_positioning": "48-hour ops automation",
                    "unique_selling_proposition": "No-code governance",
                    "core_value_proposition": "Launch fast",
                    "differentiation_strategy": "Mid-market agility",
                },
                "swot_analysis": {"strengths": [{"point": "Fast setup"}]},
            },
            opportunities_json={
                "opportunities": [
                    {
                        "priority": "P0 Critical",
                        "opportunity_title": "Comparison Pages",
                        "recommended_next_action": "Publish 2 comparison pages",
                    }
                ]
            },
            platform_strategies_json={
                "linkedin": {"platform": "LinkedIn", "priority_share_pct": 40, "objective": "Pipeline", "cta": "Book demo"}
            },
        )
        db.add(strat)
        db.flush()
        db.add(
            ContentCalendarItem(
                strategy_id=strat.id,
                day_number=1,
                platform="LinkedIn",
                content_format="Carousel",
                topic="RevOps bottlenecks",
                hook="Awareness",
                caption_brief="Caption text",
                cta="Book demo",
                target_persona_name="Maya Lin",
                funnel_stage="TOFU",
                status="approved",
            )
        )
        db.add(
            SEORecommendation(
                strategy_id=strat.id,
                keyword="approval workflow software",
                cluster="Commercial",
                search_intent="Commercial",
                funnel_stage="BOFU",
                estimated_volume_band="AI-Estimated",
                priority_score=90,
                target_page_idea="/solutions/approvals",
            )
        )
        db.add(
            Campaign(
                strategy_id=strat.id,
                name="LinkedIn ABM",
                channel="LinkedIn",
                funnel_stage="MOFU",
                objective="Demo pipeline",
                allocated_budget=2500.0,
                budget_share_pct=50.0,
                estimated_kpis_json={"success_kpis": ["Demo CVR"]},
            )
        )
        db.add(
            StrategyEvaluation(
                strategy_id=strat.id,
                overall_score=86.5,
                dimension_scores_json={
                    "criteria": [
                        {"criterion": "Audience Alignment", "score": 18, "max_score": 20, "pct": 90, "reason": "Strong"}
                    ]
                },
                strengths_json=["Clear positioning"],
                gaps_json=[],
                recommendations_json={"priority_action_list": ["Launch comparison pages"]},
                summary="Well-aligned strategy.",
            )
        )
        db.commit()
        db.close()

        pdf_res = client.get(f"/api/reports/{biz_id}/pdf")
        assert pdf_res.status_code == 200
        assert pdf_res.headers["content-type"] == "application/pdf"
        assert pdf_res.content.startswith(b"%PDF-")

        for export_type in ("content-calendar", "seo", "competitors", "evaluation", "strategy"):
            csv_res = client.get(f"/api/reports/{biz_id}/csv/{export_type}")
            assert csv_res.status_code == 200
            assert "text/csv" in csv_res.headers["content-type"]
            assert len(csv_res.text.strip()) > 0

        hist_res = client.get(f"/api/reports/{biz_id}/history")
        assert hist_res.status_code == 200
        assert len(hist_res.json()["versions"]) == 1
        assert hist_res.json()["versions"][0]["evaluations"][0]["overall_score"] == 86.5
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
