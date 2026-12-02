# Yamalemma Explorer

A full-stack dashboard for the results of [Yamalemma](https://github.com/AaronY77/yamalemma), my auditor for PutnamBench's Lean 4 statements. It loads every audit report the auditor wrote (what the LLM reader suspected, what the prover attempted, what the Lean kernel accepted, and what each model call cost) into PostgreSQL and lets you browse them by run, defect type and verdict.

On the blinded 40 + 40 mutant study it reproduces the published headline: reader suspicion on 34/40 mutants and 5/40 originals, Lean-checked evidence on 19/40 mutants (95% Wilson CI 33–63%) and 1/40 originals.

## Stack

- **Backend:** Python, FastAPI, SQLAlchemy 2, PostgreSQL 16
- **Frontend:** React 19, TypeScript, Vite
- **Tests:** pytest (unit and Postgres integration tests), Vitest with Testing Library
- **Ops:** Docker multi-stage builds, Docker Compose, GitHub Actions CI

## Data model

| Table | One row per | Key columns |
| --- | --- | --- |
| `runs` | experiment run directory | `name` (unique), `prompt_version` |
| `items` | benchmark statement or planted mutant | `role`, `operator`, `problem`, `informal`, `signature` |
| `audits` | item audited in a run | `run_id`, `item_id` (unique together), `reader_claims`, `evidence_checked`, `cost_usd` |
| `claims` | formal claim the harness built | `verdict`, `probe_kind`, `edit_from`, `edit_to` |
| `model_calls` | LLM request | `stage`, `model`, token counts, `cost_usd`, `elapsed_seconds` |

Foreign keys cascade on delete so re-ingesting a run replaces it cleanly. Indexes cover the columns the API filters and joins on.

## API

| Method | Path | Returns |
| --- | --- | --- |
| GET | `/api/health` | liveness check |
| GET | `/api/runs` | runs with audit counts and total cost |
| GET | `/api/runs/{id}/summary` | detection rates with Wilson 95% intervals, overall and per defect type |
| GET | `/api/runs/{id}/audits?role=&operator=&checked=&limit=&offset=` | filtered, paginated audits |
| GET | `/api/audits/{id}` | one audit with its item, claims and model calls |

## Run it

With Docker:

```bash
git clone https://github.com/AaronY77/yamalemma ../yamalemma
EXPERIMENTS_DIR=../yamalemma/experiments docker compose up --build -d
docker compose exec backend python -m explorer.ingest /data/experiments
open http://localhost:8080
```

Without Docker (needs a local PostgreSQL):

```bash
cd backend
pip install -e ".[dev]"
export DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/explorer
python -m explorer.ingest ../../yamalemma/experiments
uvicorn explorer.api:app --reload

cd ../frontend
npm install
npm run dev
```

## Tests

```bash
cd backend && DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/explorer_test pytest
cd frontend && npm run typecheck && npm test
```

The backend integration tests load six real audit reports (one of each mutant/original × reader/Lean-checked outcome) from `backend/tests/fixtures` into a fresh database and exercise ingestion and every endpoint.
