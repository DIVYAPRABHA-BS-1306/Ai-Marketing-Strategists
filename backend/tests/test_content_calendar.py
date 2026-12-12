from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.business import Business
from app.models.marketing_strategy import MarketingStrategy
from app.models.user import User
from app.schemas.content import GeneratedCalendarBundleSchema, GeneratedCalendarEntrySchema


def _make_30_entries() -> GeneratedCalendarBundleSchema:
    platforms = ["Instagram", "Facebook", "LinkedIn", "Google Business Profile"]
    formats = ["Reels", "Carousels", "Educational posts", "Promotional posts"]
    items = []
    for day in range(1, 31):
        plat = platforms[(day - 1) % len(platforms)]
        fmt = formats[(day - 1) % len(formats)]
        items.append(
            GeneratedCalendarEntrySchema(
                day_number=day,
                platform=plat,
                content_pillar=f"Pillar {(day % 3) + 1}",
                content_theme=f"Theme {day}",
                content_format=fmt,
                post_title=f"Day {day}: Unique {plat} Strategy Insight",
                caption=f"Original caption for day {day} tailored for {plat}.",
                relevant_hashtags=["#Marketing", f"#Day{day}"] if plat != "Google Business Profile" else [],
                cta="Book a workflow walkthrough",
                target_persona="Maya Lin",
                marketing_objective="Drive qualified engagement",
                suggested_visual_concept=f"Visual storyboard #{day}",
                funnel_stage="TOFU" if day % 2 else "MOFU",
            )
        )
    return GeneratedCalendarBundleSchema(items=items)


def test_30_day_calendar_generate_crud_and_regenerate(tmp_path) -> None:
    db_path = tmp_path / "phase7_test.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user = User(email="cal@test.local", full_name="Cal User", hashed_password=hash_password("pass"))
    db.add(user)
    db.flush()
    biz = Business(
        user_id=user.id,
        name="NovaFlow Cloud",
        website_url="https://novaflow.example.com",
        industry="B2B SaaS",
        target_region="Global",
        monthly_budget=5000.0,
        currency="USD",
        primary_goal="Demos",
    )
    db.add(biz)
    db.flush()
    strat = MarketingStrategy(
        business_id=biz.id,
        version=1,
        status="completed",
        current_stage="completed",
        progress_pct=100,
        generation_mode="live_ai",
        brand_positioning_json={"brand_intelligence": {"brand_personality": ["Pragmatic"]}},
        opportunities_json={"personas": [{"persona_name": "Maya Lin"}]},
        platform_strategies_json={},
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
        bundle = _make_30_entries()

        with patch(
            "app.api.routes.content.generate_30_day_content_calendar",
            return_value=(bundle, "gemini-2.5-flash"),
        ):
            res = client.post("/api/content/generate", json={"business_id": str(biz_id)})
            assert res.status_code == 200
            data = res.json()
            assert len(data["items"]) == 30
            assert data["quality_report"]["total_items"] == 30
            assert data["quality_report"]["is_valid"] is True

        listed = client.get(f"/api/content/calendar/{biz_id}")
        assert listed.status_code == 200
        rows = listed.json()
        assert len(rows) == 30
        assert rows[0]["day_number"] == 1
        assert rows[29]["day_number"] == 30

        first_id = rows[0]["id"]
        upd = client.put(
            f"/api/content/{first_id}",
            json={"caption": "Updated Day 1 caption", "status": "approved"},
        )
        assert upd.status_code == 200
        assert upd.json()["caption"] == "Updated Day 1 caption"
        assert upd.json()["status"] == "approved"

        regen_entry = GeneratedCalendarEntrySchema(
            day_number=1,
            platform="Instagram",
            content_pillar="Pillar 1",
            content_theme="Fresh Theme",
            content_format="Reels",
            post_title="Regenerated Day 1 Post",
            caption="Freshly regenerated caption",
            relevant_hashtags=["#Fresh"],
            cta="Try sandbox",
            target_persona="Maya Lin",
            marketing_objective="Awareness",
            suggested_visual_concept="Animated reel",
        )
        with patch(
            "app.api.routes.content.regenerate_single_post",
            return_value=(regen_entry, "gemini-2.5-flash"),
        ):
            regen = client.post(f"/api/content/{first_id}/regenerate")
            assert regen.status_code == 200
            assert regen.json()["post_title"] == "Regenerated Day 1 Post"

        deleted = client.delete(f"/api/content/{first_id}")
        assert deleted.status_code == 200
        assert len(client.get(f"/api/content/calendar/{biz_id}").json()) == 29
    finally:
        fastapi_app.dependency_overrides.clear()
        engine.dispose()
