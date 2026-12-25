# StudyAI Frontend

React + Vite UI for the StudyAI study assistant.

## Setup

```powershell
npm install
Copy-Item .env.example .env
npm run dev
```

Set `VITE_API_URL` in `.env` to the backend base URL (default: `http://127.0.0.1:8000` in dev; same-origin in production builds).

## Build

```powershell
npm run build
npm run lint
npm run preview
```

Output goes to `dist/`. See the root `README.md` for full deployment instructions.
