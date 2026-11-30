# Intelligent Course Advisor and Degree Planning Assistant

## Project Overview

Our Marshall University CS 490 capstone helps students review coursework, check
requirements, and plan semesters. Academic records and plans can be saved through
Supabase. Results are unofficial guidance, not registration or graduation approval.

This README covers `origin/main` at `ac2fa30` (November 28, 2026); older checkouts may lack these features.

## Features

- **Degree Audit:** Shows provisionally met, remaining, and uncertain requirements.
  Enter coursework manually, search the catalog, or import a text-based PDF up to 5 MB.
- **Course Eligibility:** Checks prerequisite evidence and reports `MET`, `UNMET`,
  or `UNKNOWN`, with explanations for missing grades or unresolved conditions.
- **Schedule Generator:** Suggests up to five schedules for an active term. Compare
  sections, make supported swaps, and save generated or manually entered semesters.
- **AI Advisor:** Answers academic questions with sources. Optional Ollama models
  add semantic search and generated explanations. Audit-based suggestions can be
  added to saved drafts separately from chat.

## Technologies

- **Frontend:** JavaScript, React 19, React Router, Vite 8, Tailwind CSS 4, and CSS.
- **Backend:** Python, FastAPI, Pydantic, HTTPX, and PyMuPDF.
- **Data and AI:** Supabase PostgreSQL/Auth, optional Ollama/Qwen3, and SQLite embeddings.

See the [API guide](docs/planning_api.md), [handoff contract](docs/planning_handoff.md),
and [prerequisite pipeline](backend/scripts/PREREQUISITE_PIPELINE.md) for technical details.

## Setup

Install Git, Python 3.12+, and Node.js 22.13+ (22.x) or 24+, with npm.

```powershell
git clone https://github.com/Redden5/CS-490-Capstone.git
cd CS-490-Capstone
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend ci
```

On macOS/Linux, create the environment with `python3` and use `.venv/bin/python` below.

**Supabase setup is required.** Obtain a configured development project with catalog,
prerequisite, and offering data, the required permissions, and an Auth user account.
There is no signup screen or complete base-database installer in the repository.
See the [database reference](docs/database/README.md). Saved records require migrations
[003](backend/migrations/003_student_academic_records.sql) and [004](backend/migrations/004_student_semester_plans.sql).
Ask the maintainer which migrations are needed; do not rerun them blindly or seed production.

Create a root `.env` using values from that development project:

```dotenv
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_PUBLISHABLE_KEY=YOUR_PUBLISHABLE_KEY
SUPABASE_SECRET_KEY=YOUR_SERVER_SECRET_KEY
```

Legacy alternatives are `SUPABASE_ANON_KEY` and `SUPABASE_SERVICE_ROLE_KEY`.
Create `frontend/.env.local` for browser configuration:

```dotenv
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_PUBLISHABLE_KEY
VITE_PLANNING_API_URL=http://127.0.0.1:8000
```

The API URL is an origin, without `/api/v1`. **Never put server secrets in `VITE_`
variables or commit environment files.** For optional local AI, add these to the
root `.env`; leave them unset to use answers without models:

```dotenv
ADVISOR_CHAT_MODEL=qwen3:4b
ADVISOR_EMBED_MODEL=qwen3-embedding:0.6b
```

## Running the Application

From the repository root, run the backend and frontend in separate terminals:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```
```powershell
npm --prefix frontend run dev
```

Open [localhost:5173](http://localhost:5173); API docs are at
[127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). Restart after environment changes.
If Vite uses another port, set the backend's `FRONTEND_ORIGIN` to that origin.

For optional AI, install Ollama and start its service in a separate terminal if needed:

```powershell
ollama serve
```

With the service running, download models and index courses:

```powershell
ollama pull qwen3:4b
ollama pull qwen3-embedding:0.6b
.\.venv\Scripts\python.exe -m backend.scripts.index_advisor
```

Reindex after catalog changes; see the [local Advisor guide](docs/advisor_local.md).

## Testing

Run from the repository root. Pytest is installed separately from app dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -B -m pytest backend -ra
npm --prefix frontend test
npm --prefix frontend run lint
npm --prefix frontend run build
```

Tests use local fixtures and mocks, without live Supabase/Ollama. Leave model settings
unset for offline testing. Separate database staging runners are not included.

## Deployment

For Vercel, use `frontend` as the frontend project root, `npm run build`, and `dist`
as output. `frontend/vercel.json` supports React Router paths; it does not proxy APIs.
The separate backend uses the repository root and `backend.main:app` in `pyproject.toml`.
Set frontend `VITE_` values before building, including the HTTPS backend URL.
Set backend Supabase variables and `FRONTEND_ORIGIN` to the frontend origin.
Include the source CSV/JSON files under `backend/scripts/` in the backend deployment.

`ENABLE_DIRECT_EVALUATION=0` disables public direct audits, not saved-record evaluation.
Schedule, transcript, and chat routes still lack authentication; CORS and
browser sign-in do not protect them. Verify access controls before public use.

Ollama always connects at `127.0.0.1:11434` on the backend machine. A Vercel backend
cannot use a laptop's Ollama service. Host FastAPI and Ollama together behind a
reachable HTTPS API for model-backed answers, or use deterministic answers on Vercel.

## Limitations

- Personal audits support **Computer Science B.S., 2026–2027** only. Credits and GPA
  are estimates; transfers, repeated courses, substitutions, and shared credits need review.
- Advisor schedule data covers Fall 2026 (`202701`). Planner uses database offerings;
  neither is a live registration feed. Unknown evidence can leave schedules tentative.
- Automatic scheduling excludes flexible attribute requirements and compound science/lab
  choices. Manual edits and Advisor draft additions are not automatically revalidated.
- Chat history is temporary, context is limited to course codes, and answers can be wrong.
