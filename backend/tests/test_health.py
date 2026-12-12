from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.core.exceptions import AppException
from app.db.base import Base
from app.main import app as fastapi_app
import app.models  # noqa: F401


def test_all_models_registered() -> None:
    expected_tables = {
        "users",
        "businesses",
        "website_analyses",
        "competitors",
        "customer_personas",
        "marketing_strategies",
        "content_calendar",
        "seo_recommendations",
        "campaigns",
        "strategy_evaluations",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))


def test_alembic_initial_migration_applies_cleanly(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "migration_test.db"
    test_url = f"sqlite:///{db_file.as_posix()}"

    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))
    monkeypatch.setenv("DATABASE_URL", test_url)

    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        command.upgrade(alembic_cfg, "head")
        engine = create_engine(test_url)
        inspector = inspect(engine)
        tables = set(inspector.get_table_names())
        expected = {
            "users",
            "businesses",
            "website_analyses",
            "competitors",
            "customer_personas",
            "marketing_strategies",
            "content_calendar",
            "seo_recommendations",
            "campaigns",
            "strategy_evaluations",
        }
        assert expected.issubset(tables)
        engine.dispose()
    finally:
        get_settings.cache_clear()


def test_health_endpoint_returns_valid_payload(client) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["app_name"] == "Autonomous AI Digital Marketing Strategist"
    assert payload["version"] == "0.1.0"
    assert "status" in payload
    assert "database_connected" in payload
    assert "gemini_configured" in payload
    assert "GEMINI_API_KEY" not in payload
    assert "JWT_SECRET_KEY" not in payload


def test_global_error_handler_formats_app_exception(client) -> None:
    @fastapi_app.get("/api/v1/_test-error")
    def _raise_test_error() -> None:
        raise AppException(message="Sample controlled error", status_code=418, code="TEAPOT_TEST")

    response = client.get("/api/v1/_test-error")
    assert response.status_code == 418
    body = response.json()
    assert body["error"]["code"] == "TEAPOT_TEST"
    assert body["error"]["message"] == "Sample controlled error"
