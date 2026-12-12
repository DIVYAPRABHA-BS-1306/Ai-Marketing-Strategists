import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.api.routes.business import router as business_router
from app.api.routes.campaigns import router as campaigns_router
from app.api.routes.competitive_intelligence import router as competitive_intel_router
from app.api.routes.competitors import router as competitors_router
from app.api.routes.content import router as content_router
from app.api.routes.evaluations import router as evaluations_router
from app.api.routes.health import router as health_router
from app.api.routes.reports import router as reports_router
from app.api.routes.seo import router as seo_router
from app.api.routes.strategies import router as strategies_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.core.rate_limit import RateLimitMiddleware


def create_app() -> FastAPI:
    setup_logging()
    settings = get_settings()
    logger = logging.getLogger(__name__)

    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        description="AI-powered digital marketing intelligence, strategy synthesis, and campaign planning API.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(RateLimitMiddleware, max_requests_per_minute=120)

    register_exception_handlers(app)
    app.include_router(health_router, prefix=settings.API_V1_PREFIX)
    app.include_router(auth_router)
    app.include_router(business_router)
    app.include_router(competitors_router)
    app.include_router(strategies_router)
    app.include_router(content_router)
    app.include_router(seo_router)
    app.include_router(campaigns_router)
    app.include_router(evaluations_router)
    app.include_router(competitive_intel_router)
    app.include_router(reports_router)

    logger.info("FastAPI application initialized (environment=%s)", settings.ENVIRONMENT)
    return app


app = create_app()
