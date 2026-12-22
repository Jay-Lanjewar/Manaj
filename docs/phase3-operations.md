# Operations and deployment

## Architecture

Host the React build as a static site. Run one FastAPI web service with a persistent MongoDB database. The API includes a notification worker that polls the stored enquiry records. Use an R2-compatible object store for uploaded media. Clerk serves the existing staff sign-in and SMTP delivers optional alerts. Bundled assets remain available without object storage.

## Configuration

The backend reads environment variables and optionally backend/.env for local development. Keep production values in the hosting provider's environment. Do not commit credentials.

| Variable | Purpose |
| --- | --- |
| MONGO_URL, DB_NAME | MongoDB connection and database name |
| CLERK_PUBLISHABLE_KEY, CLERK_SECRET_KEY, ADMIN_EMAIL | Existing staff sign-in integration and administrator list |
| CORS_ORIGINS | Comma-separated frontend origins |
| PUBLIC_SITE_URL | Full HTTPS website origin for enquiry links |
| EMAIL_ENABLED, OWNER_EMAIL | Enable delivery and select the business recipient |
| SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, EMAIL_FROM | SMTP server, optional login and sender |
| R2_ENDPOINT_URL, R2_BUCKET, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_PUBLIC_URL | Object storage endpoint, bucket, credentials and public asset origin |
| TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM, TWILIO_CONTENT_SID | Optional existing WhatsApp notifications |
| REACT_APP_BACKEND_URL | Frontend build-time API origin, without /api |
| CLERK_AUTHORIZED_PARTIES                      | Comma-separated exact frontend origins authorized to generate session tokens.                                             |
| CLERK_PROXY_URL                                              | Full HTTPS production Clerk proxy URL, including /api/__clerk.                                                                                                                          |

Clerk staging uses development keys and does not enable the
production frontend proxy. CLERK_AUTHORIZED_PARTIES must contain
the exact staging frontend origin.

Production uses live Clerk keys. CLERK_PROXY_URL must contain
the complete HTTPS frontend proxy URL, ending in /api/__clerk.
The frontend static site must rewrite /api/__clerk/* to the
backend service's corresponding API path.

SMTP uses implicit TLS and defaults to port 465. R2 uploads accept JPEG, PNG, WebP and PDF files up to 20 MiB. Set R2_PUBLIC_URL to the base URL that serves the bucket's objects. Email requires PUBLIC_SITE_URL and valid SMTP settings. The existing owner address is the fallback when OWNER_EMAIL is empty.

## Staging deployment

1. Create separate staging MongoDB, Clerk development instance, object storage bucket and email test destination. Keep staging and production data separate.
2. Create a Python 3.12 web service from the repository root. Build with `pip install -r backend/requirements.txt`. Start with `python -m uvicorn backend.server:app --host 0.0.0.0 --port $PORT` on a Linux host. Include backend/assets and backend/site_seed.json in the deployment.
3. Supply the backend environment values listed above. Check `/api/health/live` and `/api/health/ready`. Readiness requires a database connection and completed indexes.
4. Create a static site with root directory `frontend`, build command `npm ci && npm run build` and publish directory `build`. Set REACT_APP_BACKEND_URL to the staging API origin before building. Configure the SPA rewrite `/* /index.html 200` while serving existing assets normally.
5. Connect staging domains and HTTPS through the hosting provider. Set CORS_ORIGINS and PUBLIC_SITE_URL to the corresponding frontend origin. Use separate staging service accounts and existing staff access procedures.
6. Check public routes, images, brochure, enquiry persistence, notification delivery and retries, portal operations and PDF downloads with disposable data. Arrange independent verification of staff access before launch.
7. Measure staging CPU, memory and response times under gradually increasing traffic. The included local load script is fixed to loopback and is not a staging load generator.

## Production release

Repeat the staging deployment with separate production resources and approved company values. Establish database backups and an object storage retention plan. Confirm the public domain, HTTPS, SPA routes, API origin and email delivery. Run the staging checks before switching the public domain. Monitor readiness and logs after release. Keep the previous deploy available for rollback. Content changes can be republished from a saved draft.

## Local checks

Run unit tests and the frontend build as described in the root README. For the smoke script, start a disposable MongoDB on 127.0.0.1:27028 and the API on 127.0.0.1:8002 with DB_NAME=manaj_phase3_local and EMAIL_ENABLED=false. Then run

```powershell
./.venv/Scripts/python.exe scripts/local_smoke.py
./.venv/Scripts/python.exe scripts/local_load.py
```

The smoke script writes test enquiries and draft/published documents. Use a disposable database only. The load script sends 60 read requests at each of 1, 5 and 10 concurrent requests.

## Backup and recovery

Use the hosting database provider's scheduled backups where available. For a logical recovery drill, install the MongoDB Database Tools. With a disposable database and a fresh restore destination, run

```powershell
mongodump --uri=$env:SOURCE_MONGO_URL --db=manaj_staging --archive=manaj-staging.gz --gzip
mongorestore --uri=$env:RESTORE_MONGO_URL --archive=manaj-staging.gz --gzip '--nsFrom=manaj_staging.*' '--nsTo=manaj_restorecheck.*'
```

Compare collection counts, representative records and indexes. Start a staging API against the restored database and check published content and enquiries. Keep backup archives in approved storage. Object files require a separate backup or retention plan. The local drill restored three documents and compared collection counts successfully. Provider backup scheduling and production recovery remain to be verified.

## Capacity and cost

A starting point is one 512 MB web instance for low traffic, with 2 GB if measured headroom is insufficient. Local measurements do not establish production capacity. The email worker shares the API process. A restart can delay delivery until its lease expires, and SMTP may deliver duplicates after an interrupted attempt.

Indicative USD monthly costs, checked December 2026

- Render static site and starter web service approximately $7, plus usage charges. A 2 GB web service is approximately $25.
- MongoDB Atlas Flex approximately $8–30 depending on usage.
- Cloudflare R2 has usage-based storage and operation charges with included allowances.
- Clerk has a free Hobby plan with limits. SMTP, domain registration, backups, paid plans and taxes are additional.

Estimated base total is $15–37/month with the starter service or $33–55/month with the 2 GB service. Confirm regional prices and current provider terms before purchase.

Sources

- https://render.com/pricing
- https://www.mongodb.com/docs/atlas/billing/atlas-flex-costs/
- https://developers.cloudflare.com/r2/pricing/
- https://clerk.com/pricing

## Phase 4 handover

See the [company user guide](company-user-guide.md) and [final release checklist](final-release.md). The editor keeps five previous published versions and detects conflicting draft saves. Optional email configuration uses EMAIL_PROVIDER=resend and RESEND_API_KEY for provider-supported deduplication. SMTP remains available.
