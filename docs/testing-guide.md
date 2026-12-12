# Testing Guide

## Backend Automated Test Suite
Run all unit and integration tests from `backend/`:
```bash
cd backend
uv run pytest -v
```

### Coverage Areas
- `tests/test_health.py` — ORM model registration (10 tables), Alembic migration verification, `/api/v1/health`, global exception handler.
- `tests/test_business_analysis.py` — SSRF URL blocking (localhost, private IPs, metadata IPs, credentials), HTML cleaning & `"Not available"` handling, `POST /api/business/analyze` & `GET` endpoints.
- `tests/test_competitors.py` — Search API key enforcement (`503 SEARCH_NOT_CONFIGURED`), competitor analysis, listing, and comparison.
- `tests/test_strategies.py` — Strategy bundle generation (Brand Intelligence, SWOT, Gaps, Personas, Opportunities, Multi-Platform Strategies).
- `tests/test_content_calendar.py` — 30-day calendar generation, persistence, edit, status update, single-post regeneration, and deletion.
- `tests/test_seo.py` — SEO analysis persistence and honest `ai_estimated` provenance labeling.
- `tests/test_campaigns.py` — Campaign planning, custom weight normalization, daily spend math, and scenarios.
- `tests/test_evaluations.py` — 100-point deterministic rubric evaluation and before/after optimization loop.
- `tests/test_competitive_intelligence.py` — Two-business comparison and differentiated strategy generation.
- `tests/test_reports_and_security.py` — JWT auth (`register`/`login`/`/me`), rate limiting (`429`), error handling, PDF generation, all 5 CSV exports, and full end-to-end workflow.

## Frontend Build & Typecheck
```bash
cd frontend
npm.cmd run build
```
