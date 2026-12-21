# Phase 5 staging handoff and acceptance

## Current status

No Manaj staging URL exists in the connected Render workspace. No staging database, media bucket, email account or identity instance was provided. No production resources were changed. The local checkpoint is 091ce55 on audit-and-improvements. The checkpoint has not been pushed.

The local production frontend build passed and 12 unit tests passed. These results do not establish deployed behavior. Earlier local database recovery and content checks are recorded in [the release checklist](final-release.md).

## Accounts and setup

1. The company owner supplies an approved Git repository and access to a Render workspace. Make the checkpoint available to the hosting service on the staging branch. Confirm the repository is the Manaj project before deployment.
2. Create a separate MongoDB Atlas staging cluster or database and record its connection string and database name. Arrange a staging backup and restore destination.
3. Have the responsible account administrator provide the dedicated Clerk development instance and administrator account. Independent verification of the existing integration is required before any staff access. Separate editor and sales roles are not implemented.
4. Create a dedicated Cloudflare R2 staging bucket and arrange a staging asset URL. Record the endpoint, bucket name, access credentials and asset URL.
5. Create a Resend staging configuration with a company-approved sender and a staging inbox. Record the API key and intended recipient. Confirm the selected plan and sending limits with the owner.
6. Create one Render Python web service and one static site. Use separate staging service values. Enter secrets in the hosting environment, never in Git or chat.

## Backend service

Use Python 3.12 with the repository root as the working directory.

- Build command `pip install -r backend/requirements.txt`
- Start command `python -m uvicorn backend.server:app --host 0.0.0.0 --port $PORT`
- Readiness path `/api/health/ready`
- Required environment names `MONGO_URL`, `DB_NAME`, `CORS_ORIGINS`, `PUBLIC_SITE_URL`, `CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY`, `ADMIN_EMAIL`
- Email names `EMAIL_ENABLED`, `EMAIL_PROVIDER`, `RESEND_API_KEY`, `EMAIL_FROM`, `OWNER_EMAIL`
- Media names `R2_ENDPOINT_URL`, `R2_BUCKET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_PUBLIC_URL`

Use `EMAIL_ENABLED=true` and `EMAIL_PROVIDER=resend` for the staging email exercise. Optional SMTP and WhatsApp settings are listed in the operations guide. Leave optional integrations unused for this staging exercise.

## Static site

Use root directory `frontend`, build command `npm ci && npm run build` and publish directory `build`. Set `REACT_APP_BACKEND_URL` to the staging API origin before building, without a trailing /api. Set `PUBLIC_SITE_URL` and `CORS_ORIGINS` to the staging frontend origin on the backend. Configure the SPA rewrite `/* /index.html 200` while serving existing assets normally. Record both resulting staging URLs.

## Acceptance record

The owner and independent administrator reviewer must complete the staff access checks before inviting staff. Current application support is owner-only. The requested separate editor and sales roles and staff-management screen remain absent. Do not treat them as available.

- [ ] Independent administrator review completed
- [ ] Public pages, catalogue images and brochure checked on desktop and mobile
- [ ] Synthetic enquiry saved and confirmation shown
- [ ] Staff enquiry updates, notes, quotation creation and PDF checked
- [ ] Product changes, upload, preview, publication and restoration checked
- [ ] R2 object retrieved after replacement and backend restart
- [ ] Resend received at the staging inbox, retry and duplicate behavior observed
- [ ] Email failure leaves enquiry available
- [ ] Database outage and recovery checked
- [ ] Staging backup restored into a separate database and compared
- [ ] Staging load results recorded

For each staging load stage record the origin, time, request count, concurrency, errors, p50 and p95, API CPU and memory, and database latency. Start with low concurrency and increase gradually. Use synthetic enquiry data. Stop on rising errors or unacceptable latency. The existing local load script is loopback-only and must not be pointed at production. Use provider metrics for the deployed service and database.

## Release decision and rollback

Release is blocked until the checklist passes and the company owner approves. The owner must select the production services and enter separate production values. Keep the last known-good application revision and database backup available. If a release fails, return frontend and API to the previous deployment, verify readiness and preserve any newly received enquiries. For content errors, restore a previous version to draft and publish after review.

## Budget

No subscriptions were created. A continuously running estimate per environment is USD 15–37/month before usage extras, based on a $7 Render API, free static hosting and $8–30 Atlas Flex. Two continuously running environments would be approximately $30–74/month before extras. A 2 GB API costs about $25/month instead of $7.

R2 Standard includes 10 GB-month, 1 million Class A and 10 million Class B operations monthly. Resend Free lists 3,000 emails/month and 100/day. Clerk Hobby lists 50,000 monthly retained users per app and 3 dashboard seats. Render bandwidth, backups, domain registration, taxes and paid service features can add cost. Final billing depends on selected plans, regions and usage.

Pricing sources [Render](https://render.com/pricing), [Atlas](https://www.mongodb.com/docs/atlas/billing/atlas-flex-costs/), [R2](https://developers.cloudflare.com/r2/pricing/), [Clerk](https://clerk.com/pricing), [Resend](https://resend.com/pricing).
