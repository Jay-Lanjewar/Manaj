# Manaj Advanced Materials LLP – Website (PRD)

## Original problem
Professional B2B website for Manaj Advanced Materials LLP (company) showcasing its flagship brand CERGAZ (calibration gas & gas-handling). Pages: Home, About, CERGAZ Products (8), Industries (14), Quality & Safety, Contact. Lead capture forms + predefined chatbot (source=Chatbot) into one DB. Private owner admin dashboard: stats, lead table, status, notes, search/filter, CSV export. No paid AI/CRM/payment/email.

## Architecture
- FastAPI + MongoDB (`leads`, `users`), Clerk (Emergent-managed) email+password; admin via ADMIN_EMAIL=manish@manaj.in, role stored in db.users.
- React + Tailwind; product content in `frontend/src/data/site.js` (edit CONTACT phone/address there). Product photos in `frontend/public/products` (webp, from supplied zip).
- Spam: honeypot + per-IP rate limit (5/10 min), pydantic validation.

## Implemented (Dec 2026)
- All public pages, product catalogue with brochure specs & Enquire Now prefill
- Enquiry form + rule-based chatbot both saving to `leads`
- /admin dashboard (admin-only server-side), status/notes, filters, CSV export
- Tested: backend 17/17, frontend flows pass
- Iteration 2: office phone/address in footer + Contact, Google map, WhatsApp floating button (917977154291), gas mixture builder (lead.gas_mixture, shown in admin & CSV), CERGAZ brochure PDF at /CERGAZ-Brochure.pdf (regenerate: python scripts/make_brochure.py)

## Backlog
- P2: Admin users page for adding more admins; email notification on new lead (if wanted)
