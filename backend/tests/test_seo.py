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
from app.schemas.seo import (
    ContentTopicSuggestionSchema,
    KeywordRecommendationSchema,
    KeywordResearchBundleSchema,
    SeoActionItemSchema,
    SeoContentGapSchema,
    SeoStrategySynthesisSchema,
)


def test_seo_analyze_and_get_intelligence(tmp_path) -> None:
    db_path = tmp_path / "phase8_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user = User(email="seo@test.local", full_name="SEO Lead", hashed_password=hash_password("pass"))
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
        primary_goal="Organic demos",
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

    fake_keywords = KeywordResearchBundleSchema(
        keywords=[
            KeywordRecommendationSchema(
                keyword=f"workflow automation keyword {i}",
                keyword_type="Commercial" if i % 2 == 0 else "Long-tail",
                search_intent="Commercial" if i % 2 == 0 else "Informational",
                funnel_stage="BOFU" if i % 2 == 0 else "TOFU",
                relevance_score=85,
                competition_assessment="AI-Estimated: Moderate",
                estimated_volume_band="AI-Estimated (No live SEO API connected)",
                estimated_difficulty=45,
                priority_score=90 - i,
                business_relevance="Directly tied to core approval product",
                suggested_landing_page="/solutions/approvals",
            )
            for i in range(10)
        ]
    )
    fake_gaps = SeoContentGapSchema(
        competitor_covered_topics=["SOC2 workflow governance"],
        missing_landing_pages=["/compare/novaflow-vs-flowgrid"],
        missing_educational_articles=["How to automate vendor approvals"],
        long_tail_opportunities=["no code slack approval workflow for finance"],
        local_search_opportunities=["workflow automation consulting north america"],
    )
    fake_synthesis = SeoStrategySynthesisSchema(
        content_topics=[
            ContentTopicSuggestionSchema(
                blog_title=f"SEO Guide {i}",
                target_keyword=f"workflow automation keyword {i}",
                article_outline=["Intro", "Steps", "Checklist"],
                seo_headings=["H1: Guide", "H2: Steps"],
                meta_title=f"SEO Guide {i} | NovaFlow",
                meta_description="Actionable workflow automation guide.",
                suggested_url=f"/blog/seo-guide-{i}",
            )
            for i in range(3)
        ],
        action_plan=[
            SeoActionItemSchema(
                category=cat,
                priority="P0 Critical",
                recommendation=f"Improve {cat}",
                evidence_source="Website & competitor audit",
                expected_impact="Higher organic CTR",
            )
            for cat in ("On-page SEO", "Technical SEO", "Content SEO", "Local SEO", "Internal linking")
        ],
    )

    try:
        client = TestClient(fastapi_app)
        with (
            patch(
                "app.api.routes.seo.generate_keyword_research",
                return_value=(fake_keywords, "gemini-2.5-flash", "ai_estimated"),
            ),
            patch("app.api.routes.seo.analyze_seo_content_gaps", return_value=(fake_gaps, "gemini-2.5-flash")),
            patch(
                "app.api.routes.seo.generate_seo_topics_and_action_plan",
                return_value=(fake_synthesis, "gemini-2.5-flash"),
            ),
        ):
            res = client.post("/api/seo/analyze", json={"business_id": str(biz_id)})
            assert res.status_code == 200
            body = res.json()
            assert body["metrics_source"] == "ai_estimated"
            assert "No external SEO keyword volume API" in body["metrics_disclaimer"]
            assert len(body["keywords"]) == 10
            assert len(body["action_plan"]) == 5

        fetched = client.get(f"/api/seo/{biz_id}")
        assert fetched.status_code == 200
        assert len(fetched.json()["content_topics"]) == 3
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
