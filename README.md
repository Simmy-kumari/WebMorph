# WebMorph (AdaptUI)

WebMorph is an AI-powered, intent-driven adaptive web platform. A user describes their goal in natural language, and the backend classifies the intent and returns a validated UI configuration that dynamically reconfigures the React workspace.

## Architecture
- **Frontend:** React 19 + Vite (`Frontend/`), Framer Motion transitions, Recharts analytics, and a strict allowlisted component registry (`Frontend/src/engine/registry.js`).
- **Backend:** Python FastAPI + SQLAlchemy (`Backend/app/main.py`) with SQLite (`webmorph.db`), JWT authentication, Google OAuth, Email OTP, Gemini 2.5 Flash intent detection with deterministic fallback (`Backend/app/intent_engine.py`), Pandas analytics, and PDF/DOCX/Excel exports.
- **Note on Legacy Files:** Older Django-era folders (`Backend/api/`, `Backend/config/`, `Backend/engine/`) are inactive legacy references and are not used by the active FastAPI server (`Backend/app/main.py`).

## Supported Intents & Workspaces
1. `PRODUCT_SEARCH` (`product_workspace`) — Search & filter laptops/smartphones.
2. `PRODUCT_COMPARISON` (`product_workspace`) — Side-by-side spec comparison & recommendations.
3. `SALES_REPORT` (`sales_workspace`) — CSV/Excel upload, Pandas KPIs, Recharts visualizations, Excel/PDF export.
4. `LEARNING` (`learning_workspace`) — Study roadmaps, interactive lessons, quizzes, and progress tracking.
5. `CAREER_GUIDANCE` (`career_workspace`) — Target role roadmaps and skill-gap analysis.
6. `RESUME_OPTIMIZATION` (`resume_workspace`) — PDF/DOCX resume upload, ATS keyword matching, and PDF/DOCX export.
7. `GENERAL_ASSISTANCE` (`general_workspace`) — Low-confidence clarification questions and quick workspace actions.

## Key API Endpoints
- **Auth:** `POST /auth/register`, `POST /auth/login`, `POST /auth/send-otp`, `POST /auth/verify-otp`, `GET /auth/google`, `GET /auth/google/callback`, `POST /auth/logout`, `GET /api/profile`
- **Intent & History:** `POST /api/intent/analyze`, `POST /api/intent/execute`, `GET /api/history`
- **Products:** `GET /api/products/search`, `POST /api/products/compare`, `POST /api/products/recommend`
- **Sales:** `GET /api/sales/analytics`, `POST /api/sales/upload`, `POST /api/sales/reset-sample`, `GET /api/sales/export`
- **Guidance:** `GET /api/guidance/learning`, `GET /api/guidance/career`, `POST /api/guidance/career/skill-gap`
- **Resume:** `GET /api/resume/current`, `POST /api/resume/upload`, `POST /api/resume/analyze-text`, `GET /api/resume/export`
- **Feedback & Accessibility:** `POST /api/feedback`, `GET /api/feedback`, `GET /api/preferences`, `PUT /api/preferences`

## Local Development Startup

### Backend (port 8000)
```bash
cd Backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend (port 5174)
```bash
cd Frontend
npm install
npx vite --port 5174
```

### Tests
```bash
# Backend
cd Backend && python -m pytest -v

# Frontend
cd Frontend && npm run test && npm run build
```
