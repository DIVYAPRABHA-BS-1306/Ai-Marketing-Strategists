# Installation & Configuration Guide

## Prerequisites
- Python 3.11+ and `uv`
- Node.js 20+ and `npm` (on Windows PowerShell, use `npm.cmd` / `npx.cmd`)
- PostgreSQL 16 (local installation, hosted Postgres URL, or Docker)

## 1. Environment Variables
Create `backend/.env` from `backend/.env.example`:
- `DATABASE_URL`: PostgreSQL connection string (`postgresql+psycopg://user:password@localhost:5432/spark_strategist`)
- `JWT_SECRET_KEY`: Random 32+ character secret
- `GEMINI_API_KEY`: Google Gemini API key
- `SEARCH_API_KEY` *(optional)*: Serper or Tavily API key for automated competitor discovery
- `SEO_API_KEY` *(optional)*: SerpApi key for live SEO search metrics

Create `frontend/.env` from `frontend/.env.example`:
- `VITE_API_BASE_URL=http://localhost:8000/api/v1`

## 2. Database & Backend Startup
```bash
docker compose up -d postgres
cd backend
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 3. Frontend Startup
```bash
cd frontend
npm.cmd install
npm.cmd run dev
```
Open `http://localhost:5173`.
