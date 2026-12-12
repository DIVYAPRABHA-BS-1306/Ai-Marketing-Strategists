# Autonomous AI Digital Marketing Strategist

A production-quality, full-stack SaaS platform that analyzes business websites, discovers and benchmarks competitors, synthesizes brand positioning and customer personas, generates differentiated multi-platform strategies (Instagram, Facebook, LinkedIn, Google), builds a 30-day content calendar, recommends SEO keywords, plans campaigns and budgets, evaluates strategies on a deterministic 100-point rubric, compares two competing businesses head-to-head, and exports executive PDF and CSV reports.

## Output

### Dashboard Overview
![Dashboard Overview](docs/images/dashboard-overview.jpg)

### Business & Competitor Analysis
![Business & Competitor Analysis](docs/images/business-competitor-analysis.jpg)

### Strategy Evaluation
![Strategy Evaluation](docs/images/strategy-evaluation.jpg)

### SWOT Analysis
![SWOT Analysis](docs/images/swot-analysis.jpg)

### Social Media Strategy
![Social Media Strategy](docs/images/social-media-strategy.jpg)

### SEO Intelligence
![SEO Intelligence](docs/images/seo-intelligence.jpg)

### Executive Reports & Exports
![Executive Reports & Exports](docs/images/executive-reports.jpg)

## Documentation

- [System Architecture](docs/architecture.md)
- [API Documentation](docs/api-documentation.md)
- [Database Schema](docs/database-schema.md)
- [Installation Guide](docs/installation-guide.md)
- [Testing Guide](docs/testing-guide.md)

## Quick Start

1. Copy `.env` templates (never commit real secrets):
   - `backend/.env.example` → `backend/.env`
   - `frontend/.env.example` → `frontend/.env`
2. Start PostgreSQL (`docker compose up -d postgres`) and run migrations:
   ```bash
   cd backend
   uv sync
   uv run alembic upgrade head
   uv run uvicorn app.main:app --reload --port 8000
   ```
3. Start the frontend (on Windows PowerShell use `npm.cmd`):
   ```bash
   cd frontend
   npm.cmd install
   npm.cmd run dev
   ```
4. Open `http://localhost:5173`.
