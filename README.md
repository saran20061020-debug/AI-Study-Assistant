# StudyAI

An AI-powered study assistant with:
- Student registration/login (JWT auth)
- Dashboard (streak, weekly activity, quiz average, daily goals)
- AI tutor chat (topic explanations + math)
- Notes (create/edit/delete) and PDF material uploads
- Study planner tasks by day
- Topic quizzes with scoring

## Project structure

- `backend/` ? FastAPI + SQLAlchemy + MySQL
- `frontend/` ? React + Vite

## 1) Prerequisites

- Python 3.10+ (tested with 3.14)
- Node.js 18+
- MySQL 8+ running locally (or any MySQL-compatible host)

## 2) Backend setup

```powershell
cd backend
python -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and set:
- `DB_USER` / `DB_PASSWORD` / `DB_NAME` (or `DATABASE_URL`)
- `SECRET_KEY` to a long random value
- `CORS_ORIGINS` to your frontend URL(s)

Create the database (MySQL must be running):

```sql
CREATE DATABASE studyai_db;
```

Run the API:

```powershell
cd backend
.env\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

## 3) Frontend setup

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open: http://127.0.0.1:5173

The frontend reads the API base URL from `frontend/.env` (`VITE_API_URL`).

## 4) Production build (frontend)

```powershell
cd frontend
npm run build
npm run preview
```

The built static files are in `frontend/dist/`.

## 5) Deploy

### Quick public URL (no account, temporary)
```powershell
.\deploy-public.ps1
```
This starts the backend (if needed) and exposes it through localtunnel at a random `https://<name>.loca.lt` URL. The URL is temporary and ends when the script/tunnel stops.

### Automatic deploy from GitHub (already enabled)
Every push to `main` runs `.github/workflows/ci.yml` and `.github/workflows/deploy.yml`:
- **Frontend**: built and auto-published to GitHub Pages at
  `https://saran20061020-debug.github.io/AI-Study-Assistant/`
  (uses repository Actions variable `VITE_API_URL` — update it when your backend URL changes).
- **Backend**: Docker image auto-published to `ghcr.io/saran20061020-debug/AI-Study-Assistant-backend:latest`.
- **Full-stack one-click host**: `render.yaml` Blueprint provisions backend + MySQL + frontend on Render with auto-deploy on push.

### Backend (Render/Railway/Fly/any VPS)
- Set environment variables from `backend/.env.example` (especially `DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`).
- Start command:
  ```
  uvicorn app.main:app --host 0.0.0.0 --port $PORT
  ```
- Make sure the MySQL database exists and is reachable from the service.

### Frontend (Vercel/Netlify/static host)
- Build command: `npm run build`
- Output directory: `dist`
- Set env var: `VITE_API_URL=https://your-backend-url`

### Docker (local/VPS)
```powershell
docker compose up --build
```
This starts MySQL, the API (port 8000), and the built frontend (port 5173).

## Notes / security
- Do **not** commit real `.env` files (a `.gitignore` is included).
- Change `SECRET_KEY` before deploying.
- Uploaded PDFs are stored in `backend/uploads/` (local disk). For cloud deploys, use persistent storage.
