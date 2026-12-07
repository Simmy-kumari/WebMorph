# WebMorph (AdaptUI) — Implementation Plan

**Track:** Interfaces that reconfigure around user intent  
**Core Principle:** One React app, one adaptive engine (`PlanRenderer` + `registry.js`), and a Django backend that computes real data, detects intent, and validates every UI plan against its intent recipe.

## Stages

### Stage 1: Backend Setup & Engine Core
- Preserve `Backend/.env`; add `.gitignore`, pinned `requirements.txt`, `Backend/.env.example`.
- Configure `config/settings.py` (DRF, CORS for `http://localhost:5173`, `X-Guest-Id`, rate limiting, SQLite with PostgreSQL-ready env toggle) and `config/urls.py`.
- Build `engine/`:
  - `schema.py`: Single source of truth for UI Plan schema, slots, densities, intents, and allowlisted component IDs.
  - `recipes.py`: Per-intent workflow steps, required/optional components, default density, controls, accent colour, and Variant A & B definitions.
  - `validator.py`: Merges raw plan with recipe, drops unknown component IDs, forces required components, caps at 8 visible components, guarantees at least 1 `primary` slot, filters workflow steps to included components, assigns slots by priority, and records `adaptations`.
  - `signals.py`: Extracts urgency (`urgent`, `now`, `today`, `asap`, `immediately`), viewport class (`mobile`, `tablet`, `desktop`), accessibility flags, and feedback/history signals.
  - `sample_data.py`: Deterministic seeded failed-transactions day (with planted `GATEWAY_TIMEOUT` incident after a config-deploy event), related event log, 8 fictional laptops + 8 fictional smartphones catalogue, sample sales CSV dataset, learning roadmap, and daily tasks.
  - `analysis.py`: Computes root cause in Python (counts by code, bank, hour; spike detection; dominant factor percentage), filters/ranks related events, generates resolution checklist, scores product recommendations (Best overall, Best budget, Best performance), and parses CSV sales metrics.
  - `classifier.py`: Deterministic keyword classifier for all 6 intents (`investigate_issue`, `compare_products`, `analyze_report`, `learn_topic`, `manage_tasks`, `quick_action`) with confidence < 0.5 triggering `follow_up_question`.
  - `management/commands/demo_check.py`: Runs 6 demo prompts and verifies intent, workflow steps, required components, no unknown IDs, and mobile/urgency signal adaptation.
  - `tests.py`: Automated tests for classifier, validator, root-cause computation, product scoring, guest isolation, rate limit, CSV parsing, and invalid/empty/oversized input.
- Build `api/`:
  - `models.py`: `AdaptationHistory`, `Feedback`, `UserPreference`.
  - `serializers.py`, `views.py`, `urls.py`: `/api/health/`, `/api/adapt/`.

### Stage 2: Frontend Shell, Engine Basics & `investigate_issue` End-to-End
- Plain JavaScript + plain CSS with CSS variables (no TypeScript, no Tailwind), `@fontsource/inter`, `@fontsource/space-grotesk`, `framer-motion`, `recharts`, `lucide-react`.
- Blue-to-violet outer frame, 28px rounded `#F4F1EA` cream window, white sidebar (`New chat`, `Search chats`, `Library`, `Recent chats`), `Home`, `Loading`, `Results` screens.
- `src/engine/schema.js`, `src/engine/registry.js`, `src/engine/PlanRenderer.jsx` with Framer Motion `layoutId` animations.
- Full `investigate_issue` workflow (`Failed Transactions -> Root Cause -> Related Events -> Resolution`), "Compare with normal dashboard" toggle (~20 widgets), "Why this interface?" panel, "Adaptation signals" chips, and "Under the hood" drawer.

### Stage 3: Other Five Workspaces & CSV Upload
- Full `compare_products` workspace with `ProductImage` SVG illustrations (and `/images/products/<id>.jpg` override), filters, sorting, compare tray (up to 3), side-by-side table with best-value highlighting, and recommendations.
- `analyze_report` with `POST /api/upload-csv/` (max 2 MB CSV).
- `learn_topic`, `manage_tasks`, and `quick_action` workspaces.

### Stage 4: Gemini Integration, Model Fallback, Cache, Rate Limit & Context Signals
- `engine/gemini_client.py` using `google-genai` with structured JSON schema, `GEMINI_MODEL` + `GEMINI_MODELS` fallback on 404/429, 15s timeout + 1 retry.
- Prompt+signals plan caching and 20/min/guest rate limiting.

### Stage 5: Accessibility, Preferences, Feedback Adaptation, History & Demo Reset
- `GET/PUT /api/preferences/`, `POST /api/feedback/` (rule-based Variant A/B switching on "Not helpful"), `GET/DELETE /api/history/`, `POST /api/reset/`.
- Frontend A-/A/A+, high contrast, simplified layout, larger buttons, reduced motion, keyboard focus.

### Stage 6: Responsive Polish, Offline Check, README, Demo Script & Final Test Run
- 390px mobile to desktop verification, offline check, complete `README.md` (including "Add product images" file list), 3-minute demo script, and full backend + frontend test run.
