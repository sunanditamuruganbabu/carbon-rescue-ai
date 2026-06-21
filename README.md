# Ledger — Carbon Footprint Awareness Platform

A small, fully-working tool for estimating your annual carbon footprint, exploring "what-if" changes to your habits, and getting personalized reduction tips — built for the Hack2Skill "smart dynamic assistant" challenge.

## Chosen vertical

**Personal carbon footprint awareness.** The platform helps an individual understand where their emissions come from (electricity, car travel, flights, diet), experiment with changes before committing to them, and get coaching that's grounded in their actual numbers rather than generic advice.

## Approach and logic

Rather than building the maximum number of features, this project is deliberately scoped to four tools that each map directly to a challenge keyword:

| Feature | Challenge keyword it demonstrates |
|---|---|
| **Calculator** | Practical, real-world usability — a footprint estimate from everyday inputs |
| **What-If Simulator** | Logical decision making — compare two scenarios and see the consequence of a choice |
| **AI Coach** | Smart dynamic assistant + personalized insights — advice generated from *your* breakdown, not static copy |
| **History** | User context awareness — the assistant's context is built from your own saved data over time |

The reasoning behind this scope: a smaller set of fully-working, well-tested features is more defensible under evaluation than a larger set of partially-working ones, especially under a limited-attempts submission process.

## How the solution works

**Backend** (FastAPI + SQLAlchemy + SQLite):
- `calculate_footprint()` applies transparent, documented emission factors (kWh, km, flights, diet pattern) to produce a yearly CO2e estimate and a category breakdown. The model is intentionally simple and auditable rather than a black box.
- The **What-If Simulator** runs the same calculation twice (baseline vs. adjusted) and returns the delta — no new logic, just composition of the existing calculator, which keeps the codebase small and the behavior easy to reason about.
- The **AI Coach** builds a prompt from the calculated breakdown and calls the Gemini API for 3 ranked, personalized suggestions. If no API key is configured, it **falls back to a deterministic rule-based generator** that ranks suggestions by which category contributes most to the user's total. This means the app has no hard runtime dependency on an external service for its core functionality, and is always demoable.
- **History** is a single table (`footprint_entries`); every saved calculation is a row, and the history list is just that table ordered by time. This keeps the schema to one table while still supporting save/list/delete/chart.

**Frontend** (React + Vite + Tailwind):
- Four pages — Calculator, What-If, Coach, History — sharing a common `FootprintForm` component and a `FootprintBar` visualization (a segmented bar showing the electricity/transport/flights/diet split), so the same visual language is used everywhere a footprint appears.
- Every page that calls the API handles loading, error, and empty states explicitly via a small `useAsyncAction` hook, rather than only handling the happy path.
- Accessibility is built in, not bolted on: every input has a real `<label>`, focus rings are visible and never suppressed, the chart has an `aria-label`, the footprint bar uses `role="img"` with a generated text description of its segments, and `prefers-reduced-motion` is respected.

## Setting up the AI Coach

The coach works immediately with rule-based tips. To enable Gemini-generated tips:

1. Get a free API key at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Copy `backend/.env.example` to `backend/.env`
3. Set `GEMINI_API_KEY=your-key-here`
4. Restart the backend

No code changes needed — the coach service checks for a configured key at request time and switches behavior automatically (`CoachResponse.source` tells you which path was used: `"ai"` or `"rules"`).

## Assumptions made

- Emission factors (electricity per kWh, car per km, flights per trip, diet per year) are **global-average approximations**, not region-specific figures. This is stated explicitly in the calculator's docstring and in the UI ("global average") rather than presented as precise. A real-world version would let users select a country/region for grid-intensity accuracy.
- "Diet type" is modeled as 4 discrete categories rather than a detailed food log, trading precision for a usable, low-friction input.
- The What-If Simulator is stateless by design (nothing is persisted) — it's for exploration. Only the Calculator's "Save to history" action writes to the database. This was a deliberate scope decision to avoid an ambiguous data model where it's unclear whether a "simulation" is a real entry.
- No user accounts/authentication: saved entries are scoped to an opaque per-browser `X-Session-Id` (generated client-side, stored in `localStorage`) rather than a real account, so this remains a single-user-feeling local tool with no login -- but it does mean two different browsers/clients can no longer see or delete each other's history, which the original unscoped version allowed. See `SECURITY.md` for what this does and doesn't protect against.

## Running it locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # optionally add your Gemini key
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`. Interactive API docs at `http://localhost:8000/docs`.

**Important:** run `uvicorn` from inside the `backend/` directory — the `.env` file is loaded relative to the current working directory.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` and expects the backend at `http://localhost:8000/api` (configurable via `VITE_API_URL`).

### Tests

```bash
# Backend
cd backend && pytest -v

# Frontend
cd frontend && npm test
```

## Tech stack

- **Backend:** FastAPI, SQLAlchemy 2.0, Pydantic v2, SQLite, slowapi (rate limiting)
- **Frontend:** React 18, Vite, Tailwind CSS, React Router, Chart.js
- **AI:** Google Gemini (`gemini-1.5-flash`), with rule-based fallback
- **Testing:** pytest (backend), Vitest + Testing Library (frontend)

## Project structure

```
backend/
  app/
    core/        # config, database session
    models/       # SQLAlchemy ORM models
    schemas/      # Pydantic request/response shapes + validation
    services/     # calculation engine, AI coach logic
    routers/      # API endpoints
    main.py       # app wiring: CORS, rate limiting, error handling
  tests/
frontend/
  src/
    api/          # fetch client with normalized error handling
    components/   # FootprintForm, FootprintBar, NavBar, state views
    hooks/        # useAsyncAction
    pages/        # Calculator, Simulator, Coach, History
```
