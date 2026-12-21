# Manaj Advanced Materials

React website and company portal, FastAPI API and MongoDB. Public content is served from the published content document, with bundled content as a fallback. The existing Clerk integration controls access to the portal.

## Local development

Use Node.js 24, npm 11, Python 3.12 and a local MongoDB instance. From the repository root in PowerShell

```powershell
Copy-Item backend/.env.example backend/.env
Copy-Item frontend/.env.example frontend/.env
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location frontend
npm ci
Set-Location ..
```

Set `MONGO_URL` and `DB_NAME` to your disposable local database. Supply the existing development Clerk configuration to use the portal. Email is disabled by default. Start the API and frontend in separate terminals

```powershell
./.venv/Scripts/python.exe -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

```powershell
Set-Location frontend
npm start
```

Open [localhost:3000](http://localhost:3000). Public pages do not require Clerk. The frontend API origin is set by `REACT_APP_BACKEND_URL` at build time, without `/api`. An empty value uses the frontend origin.

## Company portal

Open `/admin` with an existing administrator account. Enquiries support filtering, notes, status updates and linked quotations. Website contains structured content, product editing and media selection. Save a draft, review the preview, then publish the saved draft. Public pages receive published content only. Uploads require configured object storage. Notifications shows pending and failed email delivery and permits retries.

The existing administrator role is shared across portal modules. Separate content-editor and sales roles are not implemented. Preview is a structured summary, and concurrent edits share one draft.

## Verification

```powershell
./.venv/Scripts/python.exe -m pytest backend/unit_tests -n 0 -q
Set-Location frontend
npm run build
```

The scripts in `scripts/` target only the specified loopback development ports. See [operations and deployment](docs/phase3-operations.md) for isolated smoke checks, load checks, backup recovery, configuration and hosting. Older integration suites under `backend/tests` have external dependencies and were not run.

## Deployment

Build the frontend with `npm ci` and `npm run build` in `frontend`. Serve `frontend/build` with an SPA fallback. Install `backend/requirements.txt` and start the API from the repository root. See [operations and deployment](docs/phase3-operations.md) for the complete checklist. No public deployment has been performed.

## Company handover and release

- [Company user guide](docs/company-user-guide.md)
- [Final release checklist](docs/final-release.md)
