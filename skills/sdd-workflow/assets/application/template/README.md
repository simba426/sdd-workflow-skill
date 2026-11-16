# __APP_NAME__

Vue 3 + TypeScript + Vite + Element Plus + Router + Pinia + Axios; FastAPI + Pydantic Settings + Uvicorn. Selected theme: __THEME_NAME__. Python 3.11+ and Node.js 22.12+ are supported.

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

Vite serves port 5173 and proxies `/api` to port 8000. For a production build set `VITE_API_BASE_URL` or provide a same-origin `/api` reverse proxy. The demo list works without the backend; its health-check button verifies a live request.

Verify with backend `python -m pytest tests -q` and frontend `npm test`, `npm run build`. Commit the generated npm lockfile after installing dependencies.

The API returns `{code, message, data, requestId}`. Success uses HTTP 200 and code 20000; validation uses HTTP 422/code 40401; internal failure uses HTTP 500/code 50001. `X-Request-ID` joins response and server logs. Pagination uses `{pageNum, pageSize, total, totalPage, list}`. Authentication, database, tenant and deployment integrations are chosen separately.

This generator does not initialize SDD. If requested, use the Skill's `sdd.py init` entry after checking its targets. Preview builds expose three theme links for review; ordinary builds contain only the selected theme.
