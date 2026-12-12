import logging
from datetime import datetime, timezone

from fastapi import APIRouter

from app.ai.gemini_service import GeminiService
from app.core.config import get_settings
from app.db.session import check_db_connection
from app.schemas.health import HealthResponse

router = APIRouter(tags=["Health"])
logger = logging.getLogger(__name__)


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Return service readiness, DB connectivity, and AI configuration status (without secrets)."""
    settings = get_settings()
    db_ok, db_err = check_db_connection()
    gemini = GeminiService()

    if not db_ok:
        logger.warning("Health check DB probe failed: %s", db_err)

    return HealthResponse(
        status="ok" if db_ok else "degraded",
        app_name=settings.APP_NAME,
        version="0.1.0",
        environment=settings.ENVIRONMENT,
        database_connected=db_ok,
        database_error=db_err if settings.ENVIRONMENT == "development" else None,
        gemini_configured=gemini.is_configured,
        timestamp=datetime.now(timezone.utc),
    )
