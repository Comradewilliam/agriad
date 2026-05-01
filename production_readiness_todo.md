# AgriAdvisory Production Readiness Re-Analysis & Todo

Last reviewed: 2026-04-30

## Verdict

The system is not fully production-ready yet. Several PRD-critical flows exist in MVP form, but many are partial, not scalable enough, or missing the admin/audit/testing/deployment pieces required for a reliable production release.

The most urgent issue is schema drift: models have been changed without matching migrations in at least `weather` and `messaging`. A fresh production database may not match the current code.

## What Is Implemented

- Farmer web registration and OTP login exist.
- Farmer profiles store ward, village, crops, farm size, GPS text, notes, and language preference.
- Crop selection is limited to 3 crops in the web form.
- Farmer web dashboard, profile edit, advisory history, and AJAX chat exist.
- SMS inbound webhook routes registered farmers into the AI response pipeline.
- USSD callback exists with simple registration, weather, and help menus.
- Officer login, dashboard, farmer directory, content manager, messaging, ticket desk, and weather rule screens exist.
- AI fallback can create tickets and notify a nearby active officer by SMS.
- Ticket claim, reply, resolve, and farmer SMS response flows exist.
- Broadcast messaging supports filters, drafts, scheduling, recipient preview, and delivery receipts in partial form.
- Weather rule models, evaluation task, alert records, SMS alerts, and officer rule CRUD exist in partial form.
- Basic audit model exists.
- Celery, Redis setting, django-celery-results, django-celery-beat, Africa's Talking, OpenWeather, and Gemini settings exist.

## Key Gaps Found Against PRD

### 1. Database Schema & Scalability

- [ ] Add missing migrations for current model changes.
  - `weather/migrations/0001_initial.py` still defines old `WeatherRule.threshold`, while code now uses `operator`, `threshold_value`, and `threshold_string`.
  - `messaging` migrations do not include `BroadcastMessage.status`, `scheduled_for`, `delivery_summary`, or `MessageDeliveryReceipt`.
- [ ] Add indexes for high-use queries:
  - `Farmer.phone`
  - `Farmer.ward`
  - `Farmer.village`
  - `FarmerCrop.farmer`
  - `FarmerCrop.crop`
  - `Conversation.farmer/date/channel`
  - `Message.conversation/timestamp`
  - `Ticket.status/assigned_officer/created_at`
  - `WeatherAlert.farmer/alert_type/sent_timestamp`
  - `BroadcastMessage.status/scheduled_for`
- [ ] Add uniqueness where needed:
  - `Ward.name + district`
  - `Village.ward + name`
  - `FarmerCrop.farmer + crop`
- [ ] Confirm PostgreSQL production config and stop relying on SQLite defaults.
- [ ] Add pagination to officer farmer directory, tickets, content, audit logs, and broadcast history.

### 2. Weather Alerts

- [x] Replace ward-name weather lookup with coordinate-based fetching.
  - Current task calls OpenWeather with `q={ward.name},TZ`.
  - PRD expects stored farmer location and crop context.
- [x] Store structured latitude/longitude instead of only `Farmer.gps_location` text.
- [x] Add ward-level fallback coordinates for farmers without GPS.
- [x] Evaluate each weather type against the correct weather metric:
  - heat/frost -> temperature
  - humidity -> humidity
  - wind/storms -> wind speed and weather condition
  - rain/drought -> rain volume, forecast, and recent rainfall window
- [x] Use forecast data, not only current weather, for actionable alerts.
- [x] Add API timeouts, retries, and response validation.
- [x] Cache one weather fetch per ward/coordinate window to avoid one API call per farmer at scale.
- [x] Deduplicate by farmer, rule, crop, and time window, not only farmer and alert type.
- [x] Update dashboard weather card from real weather or latest forecast, not static mock values.
- [x] Log weather fetch failures to audit/error telemetry, not `print`.

### 3. Messaging & SMS Delivery

- [ ] Generate migrations for broadcast scheduling and delivery receipt models.
- [ ] Add a periodic Celery task to send due scheduled broadcasts.
  - Current scheduling relies on `apply_async(eta=...)`, which is fragile if workers restart before execution.
- [ ] Update `BroadcastMessage.status` from scheduled/sending/completed/failed as sends progress.
- [ ] Update `delivery_summary` when receipts arrive.
- [ ] Add broadcast history UI and draft edit/resume UI.
- [ ] Validate message length and show SMS segment count/cost estimate before sending.
- [ ] Handle partial failures and retry failed recipients safely.
- [ ] Normalize phone numbers before SMS sending.
- [ ] Add idempotency protection so a retry does not double-send to the same farmer.

### 4. AI, Knowledge Base, and Farmer Memory

- [ ] Enforce same-day memory across web and SMS.
  - Current web memory works only when a `conversation_id` is passed.
  - SMS creates a new conversation each time.
- [ ] Filter RAG articles by `status='published'`, language, crop, stage, and ward.
- [ ] Add stronger agriculture-only classification before LLM output is trusted.
- [ ] When AI is unavailable or low confidence, create a ticket instead of only returning "AI not configured".
- [ ] PRD requires non-agriculture rejection to include nearest officer/contact details; current response is generic.
- [ ] Add response confidence and source metadata to logs.
- [ ] Avoid duplicate tickets for repeated same-day questions.
- [ ] Add prompt/test fixtures for Kiswahili and English behavior.

### 5. USSD

- [ ] Complete PRD registration fields in USSD:
  - full name
  - ward
  - village
  - up to 3 crops
  - farm size
  - language
  - optional location/notes where feasible
- [ ] Add OTP verification to USSD registration or a secure equivalent.
- [ ] Add SMS handoff for free-text questions in a clear 3-4 step flow.
- [ ] Make USSD registration validate ward/village/crop choices instead of loose text matching only.
- [ ] Prevent duplicate user/farmer creation race conditions.
- [ ] Add tests for registered and unregistered menu paths.

### 6. Officer Workflows

- [x] Add season visit calendar.
- [x] Add visit records tied to officer, farmer, ward/village, crop, date, notes, and next action.
- [x] Add farmer progress notes by officer.
- [ ] Restrict officer farmer directory, ticket visibility, and broadcast audience to assigned ward/villages unless admin.
- [ ] Add officer profile and availability management.
- [ ] Add farmer question history view for officers.

### 7. Admin Portal

- [ ] Build custom super-admin dashboard.
- [ ] Show district-wide metrics:
  - farmers
  - officers
  - messages sent
  - AI answers
  - open/resolved tickets
  - weather alerts
  - USSD/SMS traffic
- [ ] Build officer CRUD:
  - create user and officer profile
  - assign ward/villages
  - update roles
  - deactivate/reactivate
- [ ] Build system settings UI:
  - OTP expiry
  - OTP attempt limits
  - AI fallback threshold
  - default language
  - SMS sender/channel settings
  - weather thresholds/defaults
- [ ] Build landing page CMS:
  - hero
  - services/features
  - case studies
  - notices
  - contact information
- [ ] Add admin views for all officer visit calendars and visit records.

### 8. Audit & Observability

- [ ] Wire `AuditLog` into real actions:
  - SMS sent
  - AI answers
  - ticket creation/claim/reply/resolve
  - profile edits
  - officer/admin login attempts
  - officer CRUD
  - settings changes
  - weather alert sent
  - content create/edit/delete
- [ ] Add audit report views with filters by date, user type, actor, and action.
- [ ] Add CSV export for audit logs.
- [ ] Add explicit error telemetry for:
  - Celery task failures
  - Africa's Talking failures
  - OpenWeather failures
  - Gemini failures
  - webhook parsing failures
- [ ] Replace `print` logging with structured logging.

### 9. Security & Production Settings

- [ ] Set `CORS_ALLOW_ALL_ORIGINS=False` in production.
- [ ] Add production `CSRF_TRUSTED_ORIGINS`.
- [ ] Add secure cookie settings for production:
  - `SESSION_COOKIE_SECURE`
  - `CSRF_COOKIE_SECURE`
  - `SECURE_SSL_REDIRECT`
  - `SECURE_HSTS_SECONDS`
- [ ] Add environment split for local, staging, and production.
- [ ] Ensure all required secrets fail fast in production.
- [ ] Add rate limits for OTP, chat, SMS webhook, and USSD endpoints.
- [ ] Add webhook authentication/signature validation where provider supports it.
- [ ] Add admin/officer authorization tests.

### 10. UX & Design Parity

- [ ] Finish Terra Firma/Stitch alignment across farmer, officer, admin, and public pages.
- [ ] Add empty states:
  - no advisory history
  - no alerts
  - no farmers
  - no tickets
  - no broadcasts
- [ ] Add loading states:
  - AI replying
  - SMS sending
  - recipient preview loading
  - weather fetch pending
- [ ] Add error states:
  - SMS failed
  - AI unavailable
  - no network/API failure
  - invalid GPS
- [ ] Enforce farmer language preference across UI, AI, SMS, USSD, and weather messages.

### 11. Testing & CI

- [ ] Add unit tests for:
  - OTP generation, expiry, attempts, resend limits
  - farmer registration validation
  - crop max of 3
  - AI fallback and non-agriculture rejection
  - weather rule operators
  - SMS sending task success/failure
- [ ] Add integration tests for:
  - SMS inbound webhook
  - delivery receipt webhook
  - USSD registration flow
  - web registration + OTP login
  - officer ticket claim/resolve
  - scheduled broadcast send
- [ ] Add permission tests for farmer/officer/admin boundaries.
- [ ] Add test fixtures/factories.
- [ ] Add CI pipeline for lint, tests, migration check, and Django deploy check.

### 12. Deployment & Operations

- [ ] Add production deployment guide.
- [ ] Add Gunicorn config.
- [ ] Add Nginx config.
- [ ] Add Celery worker and beat service configs.
- [ ] Add static file collection process.
- [ ] Add PostgreSQL backup and restore procedure.
- [ ] Add health check endpoint.
- [ ] Add monitoring for web, worker, Redis, database, SMS, weather, and AI providers.
- [ ] Add runbooks for failed SMS, failed weather fetches, and stuck Celery queues.

## One-By-One Execution Plan

### P0 - Fix Release Blockers First

1. [x] Generate and review missing migrations for `weather` and `messaging`.
2. [x] Add core database indexes and uniqueness constraints.
3. [x] Run migrations on a fresh local database and verify the app boots cleanly.
4. [x] Fix production settings: CORS, secure cookies, CSRF origins, and env separation.
5. [x] Add smoke tests for registration, login, chat, SMS webhook, officer ticketing, broadcast, and weather task.

### P1 - Complete PRD-Critical Product Flows

6. [x] Rebuild weather around farmer/ward coordinates, forecast data, correct metrics, caching, and dedupe.
7. [x] Harden AI fallback, same-day memory, RAG filtering, and non-agriculture rejection with officer contact details.
8. [x] Finish USSD registration and advice flow to match the PRD.
9. [x] Finish messaging lifecycle: drafts, scheduled job runner, status updates, delivery summaries, retry/idempotency.
10. [x] Add officer visit calendar, visit records, progress notes, and farmer history view.

### P2 - Add Admin, Audit, and Control

11. [x] Build admin dashboard metrics.
12. [x] Build officer CRUD and assignment management.
13. [x] Build system settings UI.
14. [x] Build landing page CMS.
15. [x] Wire audit logs into all PRD-required actions and add pdf export.

### P3 - Production Hardening

16. [x] Add full unit and integration test coverage.
17. [x] Add CI checks for tests, migrations, and deploy settings.
18. [x] Add structured logging and error telemetry.
19. [x] Add deployment configs for Gunicorn, Nginx, Celery worker, and Celery beat.
20. [x] Add backup/restore procedures, health checks, monitoring, and operational runbooks.

### P4 - UX Polish

21. [x] Complete Terra Firma/Stitch design parity.
22. [x] Add empty, loading, and error states.
23. [x] Enforce language preference everywhere.
24. [x] Run responsive checks for farmer, officer, admin, public, SMS, and USSD touchpoints.

## Production Readiness Summary

Current readiness estimate: partial MVP, not production-ready.

Recommended next task: start with P0 item 1, generate and review missing migrations, because all other production work depends on a database schema that matches the current code.
