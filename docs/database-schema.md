# Database Schema (PostgreSQL)

The schema is managed via SQLAlchemy 2.0 ORM models (`backend/app/models/`) and Alembic migrations (`backend/alembic/versions/`).

```mermaid
erDiagram
    users ||--o{ businesses : owns
    businesses ||--o{ website_analyses : has
    businesses ||--o{ competitors : tracks
    businesses ||--o{ customer_personas : defines
    businesses ||--o{ marketing_strategies : generates
    marketing_strategies ||--o{ content_calendar : schedules
    marketing_strategies ||--o{ seo_recommendations : recommends
    marketing_strategies ||--o{ campaigns : plans
    marketing_strategies ||--o{ strategy_evaluations : scores
```

## Core Tables (10)
1. `users` — Registered SaaS users (`id`, `email`, `full_name`, `hashed_password`, `is_active`, `created_at`).
2. `businesses` — Target business profiles (`id`, `user_id`, `name`, `website_url`, `industry`, `target_region`, `monthly_budget`, `currency`, `primary_goal`, `is_demo`).
3. `website_analyses` — Extracted website metadata, signals, and 13-point AI audit (`extracted_signals_json`, `opportunities_json`, `data_provenance`).
4. `competitors` — Benchmarked rivals (`positioning`, `strengths_json`, `weaknesses_json`, `threat_score`, `details_json`).
5. `customer_personas` — AI-hypothesis buyer personas (`demographics_json`, `goals_json`, `pain_points_json`, `objections_json`, `preferred_channels_json`).
6. `marketing_strategies` — Versioned strategy bundles (`version`, `brand_positioning_json`, `opportunities_json`, `platform_strategies_json`).
7. `content_calendar` — 30-day multi-platform deliverables (`day_number`, `scheduled_date`, `platform`, `content_format`, `topic`, `caption_brief`, `status`, `metadata_json`).
8. `seo_recommendations` — Keyword targets (`keyword`, `cluster`, `search_intent`, `funnel_stage`, `priority_score`, `data_provenance`).
9. `campaigns` — Planned campaigns & channel budgets (`name`, `channel`, `allocated_budget`, `budget_share_pct`, `estimated_kpis_json`).
10. `strategy_evaluations` — 100-point rubric evaluations (`overall_score`, `dimension_scores_json`, `strengths_json`, `gaps_json`, `recommendations_json`).
