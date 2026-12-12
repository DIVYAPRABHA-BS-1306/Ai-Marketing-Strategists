from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.business import Business
from app.models.competitor import Competitor
from app.models.customer_persona import CustomerPersona
from app.models.marketing_strategy import MarketingStrategy
from app.models.user import User
from app.schemas.evaluation import EvaluationQualitativeSchema, QualitativeCriterionFeedback
from app.schemas.strategies import BrandIntelligenceSchema
from app.strategies.strategy_optimizer import StrategyRevisionSchema

CRITERIA_NAMES = [
    "Audience Alignment",
    "Brand Positioning",
    "Competitor Differentiation",
    "Content Quality",
    "SEO Opportunity",
    "Platform Relevance",
    "Budget Feasibility",
    "KPI Measurability",
]


def _fake_qualitative() -> EvaluationQualitativeSchema:
    return EvaluationQualitativeSchema(
        summary="Deterministic rubric evaluated across all 8 dimensions.",
        criterion_feedback=[
            QualitativeCriterionFeedback(
                criterion=name,
                reason=f"Evaluated {name} against stored artifacts.",
                weaknesses=["Needs more case study proof"] if i % 2 else [],
                improvements=[f"Strengthen {name}"],
            )
            for i, name in enumerate(CRITERIA_NAMES)
        ],
        strategy_strengths=["Clear positioning", "Persona separation"],
        missing_elements=["30-day calendar not yet generated"],
        risk_analysis=["Monitor initial paid CPCs"],
        improvement_recommendations=["Add 2 evidence citations"],
        priority_action_list=["Generate 30-day calendar", "Run SEO keyword analysis"],
    )


def test_evaluate_and_optimize_before_after_comparison(tmp_path) -> None:
    db_path = tmp_path / "phase10_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user = User(email="eval@test.local", full_name="Eval Lead", hashed_password=hash_password("pass"))
    db.add(user)
    db.flush()
    biz = Business(
        user_id=user.id,
        name="NovaFlow Cloud",
        website_url="https://novaflow.example.com",
        industry="B2B SaaS",
        target_region="North America",
        monthly_budget=5000.0,
        currency="USD",
        primary_goal="Demos",
    )
    db.add(biz)
    db.flush()
    db.add(
        Competitor(
            business_id=biz.id,
            name="RivalOps",
            website_url="https://rival.example.com",
            positioning="Enterprise BPM",
            strengths_json=["Compliance"],
            weaknesses_json=["Slow setup"],
            differentiation_gap="48h setup",
            threat_score=70,
        )
    )
    for i in range(3):
        db.add(
            CustomerPersona(
                business_id=biz.id,
                name=f"Persona {i}",
                role_title="Ops Lead",
                messaging_angle="Fast setup",
            )
        )
    strat = MarketingStrategy(
        business_id=biz.id,
        version=1,
        status="completed",
        current_stage="completed",
        progress_pct=100,
        generation_mode="live_ai",
        brand_positioning_json={
            "brand_intelligence": {
                "brand_positioning": "48-hour ops automation",
                "unique_selling_proposition": "",
                "core_value_proposition": "Ship workflows fast",
                "differentiation_strategy": "",
                "evidence_citations": [],
            },
            "swot_analysis": {"strengths": []},
            "marketing_gaps": {"content_gaps": []},
        },
        opportunities_json={},
        platform_strategies_json={"linkedin": {"kpis": ["Demo CVR"]}, "google": {"kpis": ["CTR"]}},
    )
    db.add(strat)
    db.commit()
    biz_id = biz.id
    db.close()

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        client = TestClient(fastapi_app)
        with patch(
            "app.strategies.strategy_evaluator.run_gemini_structured_task",
            return_value=(_fake_qualitative(), "gemini-2.5-flash"),
        ):
            ev1 = client.post("/api/evaluations/evaluate", json={"business_id": str(biz_id)})
            assert ev1.status_code == 200
            b1 = ev1.json()
            assert len(b1["criteria"]) == 8
            assert sum(c["max_score"] for c in b1["criteria"]) == 100.0
            assert "not a prediction" in b1["disclaimer"].lower()
            before_score = b1["overall_score"]

        revised = StrategyRevisionSchema(
            brand_intelligence=BrandIntelligenceSchema(
                brand_positioning="48-hour ops automation",
                unique_selling_proposition="No-code SOC2 governance",
                core_value_proposition="Ship workflows fast",
                brand_personality=["Analytical"],
                brand_messaging="Launch in 48 hours",
                differentiation_strategy="Contrast 48h setup vs 6-week enterprise BPM",
                evidence_citations=["Homepage H1", "RivalOps onboarding gap"],
            ),
            platform_strategies=None,
            revision_summary="Completed USP, differentiation strategy, and evidence citations.",
        )
        with (
            patch(
                "app.api.routes.evaluations.optimize_strategy_from_evaluation",
                return_value=(revised, "gemini-2.5-flash"),
            ),
            patch(
                "app.strategies.strategy_evaluator.run_gemini_structured_task",
                return_value=(_fake_qualitative(), "gemini-2.5-flash"),
            ),
        ):
            opt = client.post(
                "/api/evaluations/optimize",
                json={"business_id": str(biz_id), "revision_instructions": "Add USP and citations"},
            )
            assert opt.status_code == 200
            b2 = opt.json()
            assert b2["before_after"] is not None
            assert b2["before_after"]["before_overall_score"] == before_score
            assert b2["before_after"]["after_overall_score"] > before_score
            assert b2["before_after"]["overall_delta"] > 0

        fetched = client.get(f"/api/evaluations/{biz_id}")
        assert fetched.status_code == 200
        assert fetched.json()["before_after"]["overall_delta"] > 0
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
