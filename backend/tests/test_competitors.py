from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.competitors.competitor_analyzer import CompetitorAIAnalysis
from app.competitors.competitor_scraper import CompetitorScrapedFacts
from app.core.config import get_settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.business import Business
from app.models.user import User


def _setup_test_db(tmp_path):
    db_path = tmp_path / "phase4_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user = User(email="owner@test.local", full_name="Owner", hashed_password=hash_password("pass"))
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
        primary_goal="Increase qualified demos",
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

    return engine, override_get_db, biz_id


def test_discover_requires_search_api_key(tmp_path, monkeypatch) -> None:
    engine, override_get_db, biz_id = _setup_test_db(tmp_path)
    fastapi_app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setenv("SEARCH_API_KEY", "")
    get_settings.cache_clear()

    try:
        client = TestClient(fastapi_app)
        res = client.post("/api/competitors/discover", json={"business_id": str(biz_id)})
        assert res.status_code == 503
        assert res.json()["error"]["code"] == "SEARCH_NOT_CONFIGURED"
    finally:
        fastapi_app.dependency_overrides.clear()
        get_settings.cache_clear()
        engine.dispose()


def test_competitor_analyze_list_and_compare_pipeline(tmp_path) -> None:
    engine, override_get_db, biz_id = _setup_test_db(tmp_path)
    fastapi_app.dependency_overrides[get_db] = override_get_db

    fake_facts = CompetitorScrapedFacts(
        source_url="https://rival-example.com",
        scraped_at="2026-12-12T00:00:00Z",
        extraction_method="httpx_bs4",
        page_title="RivalOps — Enterprise BPM",
        meta_description="Workflow orchestration for global enterprises.",
        headings=["H1: Enterprise BPM"],
        ctas=["Request Demo"],
        pricing_available="Not available",
        social_media_links=["https://linkedin.com/company/rivalops"],
        main_keywords=["enterprise", "workflow", "orchestration"],
        summarized_context="RivalOps builds enterprise BPM.",
        source_pages=["https://rival-example.com"],
    )
    fake_ai = CompetitorAIAnalysis(
        competitor_name="RivalOps",
        business_description="Enterprise BPM provider",
        products_and_services=["BPM Suite"],
        target_audience="Fortune 500 IT",
        brand_positioning="Enterprise-grade governance",
        value_proposition="Scale global approvals",
        website_messaging="Formal enterprise tone",
        content_themes=["Compliance", "IT Automation"],
        strengths=["Strong security certifications"],
        weaknesses=["Slow onboarding"],
        positioning_differences="NovaFlow targets 48-hour ops setup vs RivalOps multi-month IT rollout.",
        product_and_service_differences="No-code vs heavy IT configuration",
        content_marketing_patterns=["Whitepapers", "Analyst reports"],
        seo_opportunities=["rivalops alternative"],
        possible_audience_overlap="Mid-market ops teams outgrowing spreadsheets",
        marketing_gaps=["Lacks transparent self-serve pricing"],
        threat_score=74,
        price_tier_score=85,
        feature_depth_score=80,
    )

    try:
        client = TestClient(fastapi_app)
        with (
            patch("app.api.routes.competitors.scrape_competitor_website", return_value=fake_facts),
            patch(
                "app.api.routes.competitors.analyze_competitor_with_gemini",
                return_value=(fake_ai, "gemini-2.5-flash"),
            ),
        ):
            res = client.post(
                "/api/competitors/analyze",
                json={"business_id": str(biz_id), "competitor_urls": ["https://rival-example.com"]},
            )
            assert res.status_code == 200
            data = res.json()
            assert len(data) == 1
            assert data[0]["name"] == "RivalOps"
            assert data[0]["verified_facts"]["source_url"] == "https://rival-example.com"
            assert data[0]["ai_inference"]["seo_opportunities"] == ["rivalops alternative"]

        listed = client.get(f"/api/competitors/{biz_id}")
        assert listed.status_code == 200
        assert len(listed.json()) == 1

        compared = client.post("/api/competitors/compare", json={"business_id": str(biz_id)})
        assert compared.status_code == 200
        comp_body = compared.json()
        assert comp_body["competitor_count"] == 1
        assert len(comp_body["positioning_chart"]) == 2
        assert "Lacks transparent self-serve pricing" in comp_body["marketing_gap_summary"]
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
