# API Documentation

Base URL: `http://localhost:8000` (Interactive OpenAPI docs available at `/docs`).

## Health & Authentication
- `GET /api/v1/health` — Service readiness, PostgreSQL connectivity, and Gemini configuration status.
- `POST /api/auth/register` — Register user (`email`, `full_name`, `password`) and return JWT bearer token.
- `POST /api/auth/login` — Authenticate user and return JWT bearer token.
- `GET /api/auth/me` — Return authenticated user profile (`Authorization: Bearer <token>`).

## Website Analysis (Phase 3)
- `GET /api/business` — List analyzed businesses.
- `POST /api/business/analyze` — Validate URL (SSRF + `robots.txt`), scrape public pages, and run Gemini 13-point analysis.
- `GET /api/business/{business_id}` — Fetch business profile.
- `GET /api/business/{business_id}/analysis` — Fetch latest website analysis & extracted source pages.

## Competitor Intelligence (Phase 4)
- `POST /api/competitors/discover` — Discover competitors via configured Search API (`SERPER`/`TAVILY`).
- `POST /api/competitors/analyze` — Scrape and benchmark user-supplied or discovered competitor URLs.
- `GET /api/competitors/{business_id}` — List analyzed competitors for a business.
- `POST /api/competitors/compare` — Build side-by-side comparison matrix & positioning chart points.

## Strategy, Personas & Multi-Platform Playbooks (Phases 5–6)
- `POST /api/strategies/generate` — Generate Brand Intelligence, SWOT, Marketing Gaps, 3–5 Personas, Opportunities, and Instagram/Facebook/LinkedIn/Google strategies.
- `GET /api/strategies/{business_id}` (and `/latest`) — Retrieve latest complete strategy bundle.

## 30-Day Content Calendar (Phase 7)
- `POST /api/content/generate` — Generate and validate 30 daily posts across platforms.
- `GET /api/content/calendar/{business_id}` — Retrieve 30-day calendar ordered by day.
- `POST /api/content/items` — Add a custom content calendar item.
- `PUT /api/content/{content_id}` — Edit title, caption, CTA, or status (`draft` | `approved` | `published`).
- `POST /api/content/{content_id}/regenerate` — Regenerate an individual post via Gemini.
- `DELETE /api/content/{content_id}` — Delete a calendar entry.

## SEO Intelligence (Phase 8)
- `POST /api/seo/analyze` — Generate categorized keywords, content gaps, topic briefs, and 5-category SEO action plan.
- `GET /api/seo/{business_id}` — Retrieve latest SEO intelligence.

## Campaign & Budget Planner (Phase 9)
- `POST /api/campaigns/plan` — Generate configurable multi-platform campaigns, budget splits, daily spend, and Low/Medium/High scenarios.
- `GET /api/campaigns/{business_id}` — Retrieve latest campaign plan.

## Strategy Evaluation & Optimization (Phase 10)
- `POST /api/evaluations/evaluate` — Compute deterministic 100-point rubric score + qualitative audit.
- `GET /api/evaluations/{business_id}` — Retrieve latest evaluation & before/after comparison.
- `POST /api/evaluations/optimize` — Revise weak sections via Gemini, create a new strategy version, and re-evaluate.

## Two-Business Competitive Intelligence (Phase 11)
- `POST /api/competitive-intelligence/compare` — Independently analyze Business A & Business B and compare positioning, content/SEO gaps, audience overlap, and untapped opportunities.
- `POST /api/competitive-intelligence/generate-strategy` — Generate an original differentiated strategy for the selected business.

## Reports & Exports (Phase 12)
- `GET /api/reports/{business_id}/pdf` — Download 15-section executive PDF report.
- `GET /api/reports/{business_id}/csv/{export_type}` — Download CSV (`content-calendar` | `seo` | `competitors` | `evaluation` | `strategy`).
- `GET /api/reports/{business_id}/history` — Retrieve saved strategy versions and historical evaluation scores.
