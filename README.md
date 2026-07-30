# TestOps AI

**AI-Orchestrated Test Execution & Failure Analytics Platform**

A full-stack platform that ingests hardware/ATE test run results, uses an LLM-based
orchestration layer to classify failures and recommend routing actions, and surfaces
everything through a React/Next.js dashboard with a natural-language query interface.

## Problem

Test engineers at hardware companies (semiconductor, RF/5G, automotive, aerospace) run
thousands of automated test cycles and spend significant time manually triaging failures
by reading raw logs. TestOps AI automates the first pass of that triage.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full breakdown.

- **Frontend:** Next.js (App Router) + TypeScript + Redux Toolkit
- **Backend:** Django + Django REST Framework
- **Database:** PostgreSQL
- **AI Orchestration:** LLM-based classification + routing service (see `backend/apps/orchestration`)
- **Auth:** JWT, role-based permissions
- **Testing:** Pytest, Jest + React Testing Library, Playwright
- **Infra:** Docker Compose, GitHub Actions CI

## Quick Start (local)

\`\`\`bash
cp .env.example .env
docker-compose up --build
\`\`\`

- Backend API: http://localhost:8000/api/v1/
- Frontend: http://localhost:3000
- API docs (Swagger): http://localhost:8000/api/docs/

## Status

Phase 1 in progress: database schema + Django foundation. See docs/ARCHITECTURE.md for build phases.
