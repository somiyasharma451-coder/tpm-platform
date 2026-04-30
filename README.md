# TPM Intelligence Platform

Production-oriented Phase 1 implementation for a Google-aligned TPM dashboard on GCP.

## What is Implemented

- FastAPI backend with endpoints for dashboard summary, daily briefing, natural-language ask, and decision tradeoffs.
- Integration clients for Jira, Fireflies, GitHub, Slack, and Calendar (stubbed data contracts ready for API wiring).
- Normalized ingestion schema and pipeline service with BigQuery serialization.
- AI services for morning briefing generation and blocker detection.
- React TypeScript frontend with dashboard cards, blocker alerting, meeting feed, briefing page, and ask bar.
- Infrastructure templates for Pub/Sub topics, BigQuery schema, and Cloud Run service deployment.
- CI workflow for backend syntax smoke-check and frontend build.
- Security/ops scaffolding for OAuth dependency, observability logging, and replay/backfill queueing.

## Local Run

### Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` to your backend API base when needed.

## Environment

Copy `.env.example` to `.env` and fill integration credentials. Keep secrets in Secret Manager for deployed environments.

## Phase 1 Acceptance Mapping

- Ingestion contracts: `backend/models/schemas.py`, `backend/services/pipeline/ingestion.py`
- Dashboard and task/blocker views: `backend/routes/dashboard.py`, `frontend/src/pages/Dashboard.tsx`
- Morning briefing: `backend/routes/briefing.py`, `backend/services/ai/briefing_agent.py`
- Blocker detection and alert source support: `backend/services/ai/blocker_detector.py`, `backend/services/integrations/slack.py`
- Reliability and readiness scaffolding: `backend/services/ops/observability.py`, `backend/services/pipeline/recovery.py`, `.github/workflows/ci.yml`


### Steps to run the backedn service from the root

cd "/Users/ujjwal/Documents/Google TPM Project"
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000

#Testing test branch 

