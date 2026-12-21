# Final release checklist

## Status

No staging or production deployment was performed. The connected hosting workspace contained no Manaj service. A dedicated staging environment, service credentials and an independent administrator review are still required. Do not switch the public domain until the acceptance checklist is complete.

## Local results

- Frontend production build and Python compilation passed.
- Unit suite passed 12 tests, including revision conflicts, email retry request consistency, quotation totals and PDF generation.
- Disposable MongoDB smoke checks passed for readiness, public content, draft isolation and enquiry persistence.
- During a local database outage, liveness returned 200, readiness returned 503 and enquiry submission returned 503. Readiness returned 200 after restart.
- The local public-content load check sent 60 requests at each concurrency level. At 1, 5 and 10 concurrent requests, p50 was 4.6, 11.9 and 27.0 ms, and p95 was 5.4, 19.0 and 78.8 ms. No errors were observed.
- These are local measurements. Backend CPU and memory were not reliably captured, and staging database metrics were unavailable.

## Release gates

- [ ] Dedicated staging services and approved company accounts available
- [ ] Independent administrator sign-in, sign-out and permissions verification complete
- [ ] Staging public pages, desktop and mobile layouts, product images and brochure checked
- [ ] Staging synthetic enquiry, lead updates, quotation creation and PDF download checked
- [ ] Staging email received and failed-delivery retry checked
- [ ] Staging object upload, reuse and survival across redeploy checked
- [ ] Staff complete product edit, draft preview, publish, conflict and restore exercises
- [ ] Staging backup restored to a separate database and records checked
- [ ] Staging load test completed with provider CPU, memory and database metrics recorded
- [ ] Production configuration, rollback plan and company sign-off recorded

## Staging and release

Follow [operations and deployment](phase3-operations.md) for build and startup commands. Use separate staging database, media bucket, email destination and identity instance. Set EMAIL_PROVIDER=resend to use the optional Resend adapter. Provide RESEND_API_KEY and EMAIL_FROM through the hosting environment. SMTP remains available with EMAIL_PROVIDER=smtp.

Resend deduplicates identical requests with the same key for 24 hours. SMTP cannot guarantee deduplication after an ambiguous delivery. A manual retry outside the provider window can produce a duplicate.

Run staging checks before selecting a production instance. Start with one 512 MB API instance only if measured staging headroom is sufficient. Record concurrency, request counts, success and error rates, p50 and p95, API CPU and memory, and database operation latency. Use synthetic enquiries and stop if errors or latency rise materially. Never load test production.

After all gates pass, deploy the approved revision to separate production resources, verify readiness and public pages, and switch the domain through the hosting provider. Check a controlled enquiry and its notification with the company. Keep the prior application revision and a tested backup available.

## Rollback

If a release fails, return the frontend and API to the previous known-good deployment through the hosting provider. Check readiness and a public page. Preserve newly received enquiries. For content-only issues, restore a prior published version to draft and publish it. For database recovery, restore a backup to a separate database and compare records before deciding how to recover any missing data. Keep media objects available across application rollbacks.

## Indicative monthly costs

A small deployment starts around USD 15–37 per month before usage extras. This assumes a $7 Render API, free static hosting, and $8–30 Atlas Flex. A 2 GB API raises the base to $33–55. Render Hobby includes one workspace seat and 5 GB outbound bandwidth, with additional bandwidth charged separately. R2 charges for storage and operations after allowances. Clerk and Resend offer limited free plans. Resend Free lists 100 emails per day. Budget separately for domain registration, backups, staging, paid plans and taxes. No staging capacity measurement supports a final size recommendation yet.

Sources [Render](https://render.com/pricing), [Atlas Flex](https://www.mongodb.com/docs/atlas/billing/atlas-flex-costs/), [R2](https://developers.cloudflare.com/r2/pricing/), [Clerk](https://clerk.com/pricing), [Resend](https://resend.com/pricing), [Resend deduplication](https://resend.com/changelog/idempotency-keys).
