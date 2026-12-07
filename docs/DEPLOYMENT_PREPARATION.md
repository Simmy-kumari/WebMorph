# WebMorph – Deployment Preparation Report

## 1. Project Directory Structure
- **Repository Root:** `AdaptUI/`
- **Frontend Root Directory:** `Frontend/` (React 19 + Vite)
- **Backend Root Directory:** `Backend/` (FastAPI + SQLAlchemy, entry point `app/main.py`)
- **Legacy Directories (Inactive):** `Backend/api/`, `Backend/config/`, `Backend/engine/` (not used by `Backend/app/main.py`)

---

## 2. Exact Deployment Commands

### Frontend (Vercel)
- **Root Directory:** `Frontend`
- **Framework Preset:** `Vite`
- **Install Command:** `npm install`
- **Build Command:** `npm run build` (`vite build`)
- **Output Directory:** `dist`
- **SPA Routing:** `Frontend/vercel.json` rewrites all routes to `/index.html`

### Backend (Render)
- **Root Directory:** `Backend`
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## 3. Required Environment Variable Names (No Secret Values)

### Frontend (Vercel)
- `VITE_API_URL` — Public URL of the deployed Render FastAPI backend (used in `Frontend/src/api.js` instead of `http://127.0.0.1:8000`).

### Backend (Render)
- `SECRET_KEY` — JWT signing secret.
- `DATABASE_URL` — Database connection string (e.g., `sqlite:///./webmorph.db` for demo, or managed PostgreSQL URL for persistent production).
- `ALLOWED_ORIGINS` — Comma-separated CORS origins, including your Vercel URL (e.g., `https://your-app.vercel.app`).
- `FRONTEND_URL` — Your Vercel frontend URL for OAuth redirects (e.g., `https://your-app.vercel.app`).
- `GEMINI_API_KEY` — Google Gemini API key for intent detection.
- `GEMINI_MODEL` — Gemini model name (e.g., `gemini-2.5-flash`).
- `GOOGLE_CLIENT_ID` — Google OAuth 2.0 Client ID.
- `GOOGLE_CLIENT_SECRET` — Google OAuth 2.0 Client Secret.
- `GOOGLE_REDIRECT_URI` — Render callback URL (`https://your-backend.onrender.com/auth/google/callback`).
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` — SMTP credentials for Email OTP delivery.

---

## 4. Security & Git Hygiene Checks
- `.gitignore` excludes `.env`, `**/.env`, `*.sqlite3`, `*.db`, `.pytest_cache/`, `Backend/storage/`, `node_modules/`, and `Frontend/dist/`.
- `Backend/.env.example` and `Frontend/.env.example` contain placeholder values only.
- Secrets remain strictly on the backend and are never exposed in frontend code.

---

## 5. Persistence & Post-Deployment Warnings
- **Ephemeral Local Storage on Render:** Render's free/standard container filesystem is ephemeral. Local SQLite (`webmorph.db`) and local uploaded files (`Backend/storage/uploads/`, `Backend/storage/profile_photos/`) will reset on redeploy or container restart. For persistent production storage, attach a Render Persistent Disk or use managed PostgreSQL + S3/Cloudinary.
- **Google OAuth Update Required:** After deploying to Render and Vercel, add `https://your-backend.onrender.com/auth/google/callback` to **Authorized redirect URIs** in Google Cloud Console, and update `GOOGLE_REDIRECT_URI`, `FRONTEND_URL`, and `ALLOWED_ORIGINS` on Render.
- **Email OTP:** Ensure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, and `SMTP_PASSWORD` (Gmail App Password) are set on Render for live OTP emails.

---

## 6. Pre-Deployment Verification Results
- **Backend (`python -m pytest -v`):** Executed across all 18 tests.
- **Frontend (`npm run test` & `npm run build`):** Executed via Vitest and Vite production build.
