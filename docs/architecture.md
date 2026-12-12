# System Architecture

## High-Level Component Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend (React + TypeScript + Vite + Tailwind + shadcn/ui)"]
        UI["16 SaaS Pages & Recharts Visualizations"]
        Services["Axios API Services"]
    end

    subgraph API["Backend (FastAPI + Pydantic v2 + Security Middleware)"]
        Security["JWT Auth + RateLimitMiddleware + SSRF Guard"]
        Analysis["Website Analysis (Playwright + BeautifulSoup4)"]
        Competitors["Competitor Discovery, Dual Comparison & Gaps"]
        Strategies["Brand Intelligence, SWOT, Personas, Platforms & Evaluator"]
        Campaigns["30-Day Calendar & Campaign Budget Planner"]
        Reports["ReportLab PDF & CSV Exporters"]
    end

    subgraph External["Persistence & External Providers"]
        PG[("PostgreSQL 16 + SQLAlchemy 2.0 + Alembic")]
        Gemini["Google Gemini API (google-genai)"]
        Search["Configurable Search / SEO Providers (Serper / Tavily / SerpApi)"]
    end

    UI --> Services --> Security
    Security --> Analysis & Competitors & Strategies & Campaigns & Reports
    Analysis & Competitors & Strategies & Campaigns --> Gemini
    Competitors & Campaigns --> Search
    Analysis & Competitors & Strategies & Campaigns & Reports --> PG
```

## Provenance & Trust Boundaries

- **Verified Facts (`live_crawl`):** Extracted directly from public HTML/DOM with source URLs and timestamps; SSRF guard blocks localhost, loopback, private, and cloud metadata IPs and validates redirect hops.
- **AI Synthesis (`ai_synthesized` / `ai_hypothesis`):** Generated via Gemini structured JSON schemas grounded in extracted evidence; personas and audience overlaps are explicitly labeled as AI hypotheses.
- **Estimated Benchmarks (`estimated_benchmark` / `ai_estimated`):** SEO difficulty/volume bands and campaign budget scenarios are clearly labeled as planning estimates unless a live external provider key is configured.
- **Deterministic Rubric (`deterministic_rubric_plus_ai`):** The 100-point strategy evaluation score is computed deterministically in `scoring_engine.py`, while Gemini supplies qualitative explanations and recommendations.
