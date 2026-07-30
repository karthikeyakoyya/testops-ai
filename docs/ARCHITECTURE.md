# Architecture

## Build Phases

- [x] **Phase 1 — Data model & Django foundation**: PostgreSQL schema (Device, TestSuite,
      TestRun, TestStep, FailureRecord), Django project structure, REST ingestion API for
      test runs, admin registration.
- [ ] **Phase 2 — AI orchestration**: LLM-based failure classifier (`apps/orchestration/services/classifier.py`)
      and natural-language query parser (`query_parser.py`), both constrained to structured
      JSON output — never raw SQL or unvalidated categories.
- [ ] **Phase 3 — Frontend dashboard**: Next.js App Router pages, Redux state for
      filters/query history, design system per `docs/design-tokens` (Lovable-style soft SaaS
      palette + dot-grid signature element), Recharts visualizations.
- [ ] **Phase 4 — Auth & roles**: JWT auth, engineer/manager/viewer permissions, audit log
      of failure re-classification.
- [ ] **Phase 5 — Testing & DevOps**: Pytest coverage on classification/routing logic,
      Jest/RTL component tests, Playwright E2E flow, Docker Compose, GitHub Actions CI.
- [ ] **Phase 6 — Deployment**: live demo deployment, final documentation pass.

## Key Design Decisions

**Why `TestStep` and `FailureRecord` are separate models.**
A test step is raw fact (what was measured). A failure record is AI-generated interpretation
(why it likely failed, and what to do next). Splitting them means re-running classification
later doesn't touch ground-truth data, and gives engineers an `override_category` field to
correct the AI — a human-in-the-loop pattern, not a black box.

**Why the AI layer never generates SQL or free-form categories.**
Both the classifier and the query parser are constrained to return JSON matching a fixed
schema (the `FailureCategory` / `RoutingAction` enums, or a validated filter spec for
queries). The LLM proposes; Django's ORM executes only validated, known-safe operations.
This is the difference between "AI workflow orchestration" and "a chatbot with a SQL
connection" — worth being explicit about in interviews.

**Why UUID primary keys.**
IDs are exposed via a public REST API. Sequential integer IDs would let anyone enumerate
every test run/device by incrementing a URL. UUIDs close that off by default.

**Why PostgreSQL over a NoSQL alternative.**
Test runs, steps, and failure records have real relational structure (a run has many
steps, a step has zero-or-one failure record, runs belong to campaigns) and the query
patterns (filter by device + date range + status + category, aggregate pass rates) are
exactly what a relational database with proper indexes is built for.

## Design System Reference

See design tokens in `frontend/src/styles/globals.css`:
- Palette: soft cool white background, indigo/violet primary gradient, mint/coral for
  pass/fail signals (not harsh red/green blocks)
- Type: Cabinet Grotesk (display) + Inter (body) + IBM Plex Mono (test IDs, serials, logs —
  the one deliberate "engineering" note in an otherwise soft SaaS aesthetic)
- Signature element: an ambient dot-grid particle field (individual points = individual
  measurements; points cluster/connect when related failures share a pattern), used
  sparingly — dashboard hero and empty states only
