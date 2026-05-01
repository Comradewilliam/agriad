# AgriAdvisory Production Readiness Gap Analysis and Prioritized Todo

## Scope reviewed
- Product requirements: `prd.md`
- Screen and interaction design: `SDD.md`
- Technical stack guidance: `TSD.md`
- Stitch assets and design system: `designs/stitch/*`, especially `designs/stitch/terra_firma/DESIGN.md`
- Current implementation: Django apps, templates, tasks, admin registrations, and tests in the repository

## Executive summary
- The project has a usable scaffold for farmer OTP auth, farmer profile storage, officer auth, SMS ingress, weather models, ticket models, and a set of visually rich templates.
- The system is not production ready. Several required flows are still mock or partial: USSD registration, live web chat, targeted messaging, officer ticket response, audit reporting, admin workflows, weather rule operations, and content management parity.
- A large part of the UI currently renders static or placeholder data while the documented business logic is missing behind it.
- The codebase also has release blockers in runtime readiness and QA: the local environment cannot run `manage.py test` because `celery` is missing, and every app test module is still empty.

## Current coverage snapshot
| Area | Documented expectation | Current state | Gap level |
| --- | --- | --- | --- |
| Farmer registration/login | Web + USSD registration, OTP login/recovery, GPS, notes, personalization | Web OTP flow exists; USSD registration is placeholder; GPS and notes are not collected in the form | Critical |
| Farmer advisory | SMS and web AI with same-day memory, history, Kiswahili/English choice | SMS ingress exists; web chat is static UI only; same-day memory is stored but not fed back into the model; English choice is not honored | Critical |
| Messaging | Officer targeting by individual, crop, farm size, village, ward | Only village filter exists; template shows message history and priorities, but backend does not support them | Critical |
| Ticketing | Broadcast open AI failures to officers, pickup, assignment, reply, resolve | Ticket create exists; pickup, assignment workflow, officer SMS reply, and resolution lifecycle are missing | Critical |
| Weather alerts | Rules by crop/location, SMS alerts, admin rule config, dedupe | Models exist; task fetches one Kakonko forecast, supports minimal matching, and lacks config UI and proper dedupe | Critical |
| Admin operations | Officer management, audit logs, reports, settings, landing page content | `admin_panel` is empty and there are no admin-facing routes/templates outside Django admin | Critical |
| Visual parity | Stitch/Terra Firma shared design system and consistent interaction states | Screens partially resemble Stitch, but rely on repeated inline CSS, Bootstrap defaults, and inconsistent shared components | High |
| Quality and deployment | Production stack, test coverage, queue workers, observability | Requirements mention Celery/Redis/PostgreSQL, but runtime and tests are not validated and deployment concerns are not codified | Critical |

## Priority 0: Release blockers

### [x] P0.1 Stabilize runtime, environment, and architecture alignment
- Implementation tasks:
  - Fix runtime blockers in `farmers/views.py` by importing `django.db.models` and `get_object_or_404`, then run `manage.py check` and `manage.py test`.
  - Standardize the local and deployable environment around the stack in `TSD.md`: PostgreSQL, Redis, Celery worker, Celery beat, Africa's Talking, OpenWeather, and Gemini.
  - Add a health check endpoint, environment validation, startup checks, and a documented bootstrap sequence.
- Technical specification:
  - Default development should use `.env` values safely, but production must fail fast when required services are absent.
  - Add `README` or ops documentation for `python manage.py migrate`, `celery -A config worker`, `celery -A config beat`, static collection, and webhook registration.
  - Replace any hidden environment assumptions with explicit checks and structured logging.
- Acceptance criteria:
  - `python manage.py check` passes.
  - `python manage.py test` executes successfully in a clean environment.
  - The app starts with web, worker, and beat processes and exposes a health endpoint.
- Testing requirements:
  - Smoke tests for startup, DB connectivity, Redis connectivity, and required env vars.
  - CI step for dependency install, migrations, tests, and static checks.
- Deployment considerations:
  - Provision PostgreSQL and Redis before release.
  - Configure separate processes for Django, Celery worker, and Celery beat.
  - Add secret management for API keys and disable `DEBUG` in production.

### [x] P0.2 Complete farmer registration and authentication across web and USSD
- Implementation tasks:
  - Extend the farmer registration form to capture all PRD fields: GPS/location, optional notes, and crop selection validation capped at 3.
  - Build the full USSD registration flow in 3-4 steps, not the current placeholder redirect.
  - Add OTP resend cooldowns, attempt limits, expiry messaging, recovery flow, and session persistence rules.
- Technical specification:
  - Store location as structured latitude/longitude plus a human-readable label; keep `ward` and `village` normalized.
  - OTP model needs resend throttling, max attempts, audit logging, and expiration enforcement at 10 minutes.
  - USSD flow should persist state per session and support registration, advice, weather, and help paths.
- Acceptance criteria:
  - A farmer can register and verify by web and by USSD.
  - A farmer can recover access with OTP and cannot bypass OTP verification.
  - Registration persists all required profile fields and reuses saved profile data on subsequent logins.
- Testing requirements:
  - Unit tests for OTP generation, resend, expiry, lockout, and verification.
  - Integration tests for web registration and simulated USSD multi-step registration.
  - Edge-case tests for duplicate phone numbers, missing village, invalid ward-village pairing, and expired OTP.
- Deployment considerations:
  - Register USSD callback endpoints with the gateway.
  - Rate-limit OTP endpoints and monitor SMS cost/volume.
  - Ensure timezone consistency for expiry and audit timestamps.

### [x] P0.3 Deliver real web chat, same-day memory, and usable advisory history
- Implementation tasks:
  - Replace the static `farmer` chat template with a working POST/AJAX flow that creates farmer messages, generates AI responses, and appends them live.
  - Pass same-day conversation history into the AI prompt instead of storing it unused.
  - Build the "AI is typing" indicator, search, date filtering, detail view, and grouped SMS thread required by the SDD.
  - Remove placeholder chat content, fake citations, fake suggested prompts, and static counts.
- Technical specification:
  - Add a dedicated chat endpoint or DRF API for farmer chat send/list actions.
  - Conversation model should support a display title or derived topic for history cards, and SMS messages should be grouped under a stable "SMS messages" thread label.
  - Respect the farmer language preference and allow English or Kiswahili where the PRD requires user choice.
- Acceptance criteria:
  - A logged-in farmer can ask a question on the web and receive a persisted response in the same thread.
  - Same-day follow-up questions use earlier same-day context.
  - Advisory history shows real web and SMS conversations with search and date filters.
- Testing requirements:
  - Integration tests for chat send/list flows and same-day memory behavior.
  - Template tests for empty, loading, and populated history states.
  - Regression tests for language selection and conversation grouping.
- Deployment considerations:
  - Consider async processing or request timeouts for model inference.
  - Capture latency metrics, failure rates, and token usage for chat requests.

### [x] P0.4 Fix AI safety, grounding, and escalation behavior
- Implementation tasks:
  - Unify `KnowledgeArticle` and `AgronomyAdvice` into one authoritative knowledge model or define a clear retrieval pipeline between them.
  - Add confidence scoring, source attribution, non-agriculture rejection, and officer fallback behavior that matches the PRD exactly.
  - Broadcast unresolved tickets to officers, let one officer claim the ticket, and expose nearest officer details to the farmer.
  - Support localized context beyond crop only: ward, village, crop stage, season, farm size, and language.
- Technical specification:
  - Retrieval should filter by crop, stage, ward, language, and source quality before prompting the model.
  - Tickets need status transitions: `open -> claimed -> replied -> resolved` plus timestamps and responder identity.
  - Non-agriculture questions should be rejected without creating noise tickets unless explicitly routed for manual review.
- Acceptance criteria:
  - AI answers remain grounded in stored content and return human fallback when confidence is low.
  - The farmer receives the correct fallback copy including the nearest officer contact where available.
  - Officers can claim and resolve escalated tickets from AI failures.
- Testing requirements:
  - Unit tests for low-confidence, non-agriculture, and grounded-answer paths.
  - Integration tests for ticket creation, officer claim, officer reply, and farmer notification.
  - Prompt-contract tests to ensure same-day memory and language rules are applied.
- Deployment considerations:
  - Store prompt/response metadata for audit and debugging.
  - Add cost controls, rate limits, and circuit breakers for model outages.

### P0.5 Implement full targeted messaging and alert operations
- Implementation tasks:
  - Replace the village-only messaging form with filters for individual farmer, crop, farm size, village, ward, and officer territory.
  - Add message drafts, scheduled sends, delivery status tracking, recipient previews, and message history.
  - Wire "send message" actions from the farmer directory and ticket screens.
- Technical specification:
  - Broadcast targeting should be query-based and access-controlled so officers can only target allowed wards/villages.
  - `BroadcastMessage` should store message type, priority, scheduled time, delivery status summary, and recipient IDs or a reproducible query snapshot.
  - Support SMS length management and multipart handling.
- Acceptance criteria:
  - Officers can target by every documented dimension and preview the exact recipient count before sending.
  - Sent broadcasts appear in real history with delivery status and audit logs.
  - Officers cannot send outside their working area unless they are admin.
- Testing requirements:
  - Query tests for each targeting combination.
  - Integration tests for send, schedule, cancel draft, and delivery webhook updates.
  - Permission tests for officer scope.
- Deployment considerations:
  - Add delivery receipt webhooks and retry strategy.
  - Monitor send rate, throughput, and cost per campaign.

### P0.6 Rebuild the weather rule engine around real farmer context
- Implementation tasks:
  - Replace the single-location Kakonko fetch with per-location or per-ward evaluation tied to stored farmer geography.
  - Support all documented conditions: rain, drought, wind, heat, humidity, frost, and storms.
  - Add admin/officer UI for weather rules and message templates, plus alert history and suppression windows.
  - Make alerts crop-aware and stage-aware, not just crop-only.
- Technical specification:
  - Weather rules should use structured thresholds, operators, and units instead of free-form strings.
  - Deduplication must be time-bounded so farmers are not spammed but can receive new alerts on later days/events.
  - Celery beat should schedule forecast syncs and rule evaluation jobs.
- Acceptance criteria:
  - Farmers receive relevant SMS alerts based on their stored location, crop, and rule matches.
  - Officers/admin can create, edit, and disable weather rules from the UI.
  - Alerts are logged with weather payload, matching rule, and delivery result.
- Testing requirements:
  - Unit tests for rule evaluation across each condition type.
  - Integration tests for forecast ingestion, dedupe, and alert delivery.
  - Edge-case tests for missing GPS, missing crop, stale weather data, and API failure.
- Deployment considerations:
  - Configure OpenWeather quotas, retry policies, and data freshness monitoring.
  - Run periodic jobs in Celery beat and alert on repeated fetch failures.

## Priority 1: Core product parity

### P1.1 Build the missing officer workflow surface
- Implementation tasks:
  - Complete the officer dashboard widgets for messages sent, weather alerts sent, and real farmer activity.
  - Add farmer directory search, filters, detail pane, question history, and direct message actions.
  - Turn ticket management into a real workspace with claim, reply, resolve, and SLA visibility.
  - Implement season visit calendar, visit records, and farmer progress notes for the officer role.
- Technical specification:
  - Add models for officer visits, planned visits, field observations, and follow-up actions.
  - Add filterable list views and detail endpoints for directory and tickets.
- Acceptance criteria:
  - Officers can see only their authorized geography, inspect farmer history, contact farmers, and track field work.
  - Visit plans and visit outcomes are stored and visible to admin.
- Testing requirements:
  - Permission and query tests for officer visibility rules.
  - Integration tests for visit scheduling, visit logging, and ticket resolution.
- Deployment considerations:
  - Add indexes on ward, village, crop, status, and created timestamps to support officer dashboards.

### P1.2 Deliver the admin portal required by the SDD and PRD
- Implementation tasks:
  - Create custom admin routes, views, and templates for: Admin Dashboard, Officer Management, Audit Logs & Reports, System Settings, Weather Rule Configuration, and Landing Page Content.
  - Implement officer CRUD, role assignment, activation/deactivation, and password setup flows.
  - Expose district-wide visibility for officers, farmers, weather activity, and visit calendars.
- Technical specification:
  - `admin_panel` should own role-aware views and reusable admin layout components instead of relying only on Django admin.
  - Add settings storage for OTP expiry, AI confidence threshold, default language, and ticket auto-escalation.
  - Add CMS-like models for editable landing-page hero, metrics, CTA blocks, and case studies.
- Acceptance criteria:
  - An admin can manage officers, inspect audit reports, adjust system settings, and edit landing content without code changes.
  - Admin sees district-wide visit records and alert activity.
- Testing requirements:
  - CRUD tests for officer management and settings updates.
  - Permission tests separating super admin from officer access.
  - UI tests for the audit report filters and landing content publishing flow.
- Deployment considerations:
  - Protect admin endpoints with strict access control, audit all changes, and require strong credentials.

### P1.3 Consolidate the knowledge base and content workflow
- Implementation tasks:
  - Resolve the split between `officers.AgronomyAdvice` and `advisory.KnowledgeArticle`.
  - Support create, edit, delete, preview, publish/unpublish, language tagging, source tagging, and government material imports.
  - Add version history and "recent edits" backed by real data, not template placeholders.
- Technical specification:
  - Use one content schema with title, body, crop, stage, ward, language, source, author, status, and optional attachments.
  - Add retrieval metadata so AI can cite the exact article or rule used.
- Acceptance criteria:
  - Officers can manage content with full metadata and the AI uses the same content store.
  - Government content sync is traceable and reviewable.
- Testing requirements:
  - CRUD tests, retrieval tests, and sync/import tests.
  - Regression tests that confirm published/unpublished content behavior.
- Deployment considerations:
  - If file uploads are enabled, configure media storage and access controls.

### P1.4 Expand audit logging, reporting, and observability
- Implementation tasks:
  - Log SMS send attempts and outcomes, AI responses, approvals, profile edits, login attempts, ticket events, settings changes, and content lifecycle actions.
  - Add report filters for date, user type, action type, and export to CSV.
  - Capture error telemetry and worker/job failures.
- Technical specification:
  - `AuditLog.details` should use stable event schemas so reports can aggregate cleanly.
  - Delivery and webhook data should be linked to broadcasts and tickets.
- Acceptance criteria:
  - Admin can filter and export reports that cover the documented audit surface.
  - Security and system activity are visible without raw DB access.
- Testing requirements:
  - Unit tests for audit events on profile updates, broadcasts, AI replies, and login failures.
  - Integration tests for report filtering and export.
- Deployment considerations:
  - Retain logs for an agreed retention period and back them up.
  - Add monitoring/alerting for failed SMS jobs and weather jobs.

## Priority 2: Design parity, UX quality, and personalization

### P2.1 Convert Stitch screens into a shared production design system
- Implementation tasks:
  - Extract Terra Firma tokens into shared CSS variables and component classes: typography, tonal surfaces, glass navigation, buttons, chips, cards, and forms.
  - Replace repeated inline `<style>` blocks with shared assets and shared layout partials for farmer, officer, and admin shells.
  - Align fonts to Manrope + Public Sans and apply the no-heavy-border visual rules from the Stitch design system.
- Technical specification:
  - Build one shared design layer in `static/css` with screen-specific partials only where needed.
  - Reuse shared nav, topbar, sidebar, and card primitives to reduce drift between screens.
- Acceptance criteria:
  - Landing, farmer auth, farmer dashboard, chat, history, officer dashboard, directory, messaging, content manager, admin audit, and officer management all follow one visual language.
  - Screens remain responsive on mobile for farmers and desktop/tablet for officer/admin.
- Testing requirements:
  - Manual responsive QA at key breakpoints.
  - Visual regression snapshots for primary screens.
  - Accessibility review for contrast, target size, and reading order.
- Deployment considerations:
  - Minify and version static assets; run `collectstatic` as part of release.

### P2.2 Add all documented interaction states and edge-case handling
- Implementation tasks:
  - Implement empty, success, and error states from the SDD: no network, SMS failed, AI not confident, officer unavailable, no history yet, no alerts yet, registration success, profile updated.
  - Add optimistic UI or loading states for chat, messaging, search, and filter operations.
  - Make broken or unsupported actions impossible to click if the backend flow does not exist.
- Technical specification:
  - Standardize state components for loading, empty, inline error, and toast/success.
  - Add backend error codes that map cleanly to user-visible messages in Kiswahili and English.
- Acceptance criteria:
  - Every major workflow surfaces clear feedback for loading, success, validation failure, and external service failure.
  - No screen shows hardcoded fake data in place of missing real states.
- Testing requirements:
  - UI tests for empty/error/success states.
  - Failure injection tests for SMS provider outage, AI outage, and weather API outage.
- Deployment considerations:
  - Add alerting and dashboards for third-party failures so support teams can explain degraded behavior.

### P2.3 Complete personalization and content customization
- Implementation tasks:
  - Actually use `language_preference` in the AI, SMS, and UI layers.
  - Add `main crop` selection where multiple crops exist and tailor dashboard/advice/history accordingly.
  - Reuse stored GPS/location until the farmer or officer updates it and surface location editing clearly.
  - Personalize nearest officer, localized notices, crop-stage advice, and weather messages.
  - Add admin-managed landing page content and district-specific copy blocks.
- Technical specification:
  - Personalization should flow from one farmer profile source of truth into weather, AI retrieval, messaging, and officer views.
  - All personalized outbound content should be reproducible from stored profile attributes.
- Acceptance criteria:
  - Two farmers with different crops, wards, stages, and language preferences see different advice, alerts, and UI copy where appropriate.
  - Landing content updates can be published by admin without template edits.
- Testing requirements:
  - Profile-driven personalization tests.
  - Regression tests for language switching and localized outbound messaging.
- Deployment considerations:
  - Audit content and personalization changes because they materially affect farmer guidance.

## Priority 3: Production hardening and QA completeness

### P3.1 Build a real automated test suite
- Implementation tasks:
  - Replace the placeholder test modules with unit, integration, and end-to-end coverage for every critical flow.
  - Add fixtures/factories for wards, villages, crops, farmers, officers, tickets, weather rules, and conversations.
  - Add webhook contract tests for Africa's Talking SMS/USSD callbacks.
- Technical specification:
  - Minimum coverage target should include auth, advisory, messaging, weather, ticketing, audit, and admin settings flows.
  - Prefer deterministic service stubs for Gemini, OpenWeather, and SMS provider behavior.
- Acceptance criteria:
  - CI blocks merges when critical flows fail.
  - All release-blocking flows have automated regression coverage.
- Testing requirements:
  - Unit tests, integration tests, UI smoke tests, and load tests for SMS burst behavior.
- Deployment considerations:
  - Run tests in CI against PostgreSQL-compatible settings, not only SQLite.

### P3.2 Prepare release, security, and operations controls
- Implementation tasks:
  - Add production settings split, secure cookie/session config, CSP where appropriate, backup strategy, and log retention.
  - Add deployment automation for migrations, static assets, service restarts, and rollback.
  - Add capacity planning for the PRD load target of about 15,000 SMS/day.
- Technical specification:
  - Deploy with Gunicorn + Nginx, PostgreSQL, Redis, Celery worker, and Celery beat as the baseline stack from `TSD.md`.
  - Add DB indexes, query review, and bulk-send batching for messaging and weather jobs.
- Acceptance criteria:
  - A release can be deployed repeatably with documented rollback.
  - Secrets, backups, and monitoring are configured before farmer traffic is enabled.
- Testing requirements:
  - Dry-run deployment in staging.
  - Load tests for queue throughput and webhook concurrency.
  - Restore test for database backup.
- Deployment considerations:
  - Use staging and production environments with separate credentials and provider callbacks.

## Recommended implementation order
1. Runtime stabilization and environment setup
2. Farmer auth completion across web and USSD
3. Live web chat plus grounded AI and ticket escalation
4. Targeted messaging and weather rule engine
5. Officer operations and directory/ticket workflows
6. Admin portal, audit reporting, and landing content management
7. Design-system consolidation, UX states, and personalization polish
8. Full automated test suite and release hardening

## Production-readiness exit criteria
- All PRD in-scope flows are implemented on web, SMS, and USSD where required.
- All SDD screens exist with real data, real actions, and documented error/empty/success states.
- The data model supports personalization, ticket ownership, weather rules, officer visits, and admin settings.
- Queue-backed jobs run reliably in production with delivery/error observability.
- The system passes automated tests, staging smoke tests, and a documented deployment checklist.