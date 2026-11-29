# __APP_NAME__

Vue 3 + TypeScript + Vite + Element Plus + Router + Pinia + Axios; FastAPI + Pydantic Settings + Uvicorn. Selected design direction: __THEME_NAME__ (`__DIRECTION__`, initial color mode `__COLOR_MODE__`). Python 3.11+ and Node.js 22.12+ are supported.

Backend, from `backend/`:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

On POSIX use `.venv/bin/python`. Set `APP_NAME`, `LOG_LEVEL`, `CORS_ORIGINS` (JSON array) through environment variables or `backend/.env`; use `.env.example` as a reference.

Frontend, from `frontend/`:

```powershell
npm install
npm run dev -- --host 127.0.0.1
```

Vite serves port 5173 and proxies `/api` to port 8000. For a production build set `VITE_API_BASE_URL` or provide a same-origin `/api` reverse proxy. Six sample routes (`/`, `/releases`, `/releases/:id`, `/create`, `/settings`, `/states`) work with in-memory data; the health-check button on `/` verifies a live `/api/health` request.

The selected starter, design direction and color mode are recorded in `application.json`. Development standards are in `docs/development-standards.md`; `AGENTS.md` requires following them. Run `python -m pytest tests -q` in `backend/`. Run `npm test` and `npm run build` in `frontend/`. Commit the npm lockfile once dependencies are resolved.

Send `GET /api/health` to check the generated API. The `X-Request-ID` header correlates responses with server logs. Authentication, database, tenant and deployment integrations are chosen separately.

This generator does not initialize SDD. If requested, use the Skill's `sdd.py init` entry after checking its targets. `--preview` builds include a disposable `/gallery` comparing all three design directions and light/dark modes; ordinary builds contain only the selected direction.
