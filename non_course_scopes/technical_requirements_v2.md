**Technical requirements v2 (expanded)**

## Architecture overview

-   Web app (templated HTML/CSS/vanilla JS) backed by FastAPI and SQL
    (SQLite dev; target Postgres in prod).
-   Visual canvases for programme/course/module with pan/zoom,
    drag/drop, CRUD APIs, and timing rollups; sidebar navigation for
    modules.
-   Views: stack/card (default) and grid/table (module) on the same
    data; zoom/level navigation; module list in sidebar.
-   Data domains: programmes, courses, academic levels, CLOs, modules,
    module objectives (CLO mappings), module introduction, topics,
    components (typed, timed, ordered, notes), additional/non-topic
    components; timing rollups.
-   Planned hosting: containerised deploy; CI/CD; migrations; backups;
    observability.

## Current capabilities

-   Programme view: courses grouped/sorted by level; zoom to course.
-   Course view: modules in sidebar and canvas; zoom to module; ordering
    and truncation polish.
-   Module view:
    -   Module intro and objectives (CLO mapping CRUD).
    -   Topics with notes; additional components bucket.
    -   Components typed (lesson/activity/resource) with colored chips,
        numbering, notes, learner time; add via modal; delete with
        confirm; drag/drop within/between topics and additional bucket;
        timing rollups to topic/module.
    -   Grid view toggle (read-only) with table display.
-   APIs: components CRUD/reorder; module intro/objectives CRUD; courses
    by programme/level.

## Planned integrations (touchpoints)

-   Referencing/reading-list service: use existing in-app reference data
    (no doc import) to produce HTML for course/module reading lists;
    select references in add-component flow; export to Moodle.
-   Content design assistants: draft module intro/objectives and
    topic/component notes; accept/edit; store structured.
-   Transcript cleaner/segmenter: ingest video, transcribe, clean, and
    suggest lesson segments mapped to topics/components.
-   Lesson builder (Rise-like) with Moodle export: author lessons tied
    to components; store IDs/links; export SCORM/HTML into Moodle.

## Data model (detail)

-   Programme: id, name, code.
-   Course: id, programme_id (nullable), code, name, academic_level,
    CLOs (course learning outcomes).
-   Module: id, course_id, module_index/order, name, module learner time
    (derived + override).
-   ModuleIntro: module_id, intro text.
-   ModuleObjective: id, module_id, text, course_lo_ids (list of ids or
    numbers).
-   Topic: id, module_id, name, notes, position/order, learner time
    (derived + override), display_number (auto/custom).
-   Component: id, course_id, module_id, topic_id (nullable for
    additional components), name, type (lesson/activity/resource),
    notes, minutes, position, display_number (auto/custom).
-   Relationships: Course → CLOs; Module → Objectives + Intro; Module →
    Topics → Components; Module → Additional Components.

## API surface (core, current)

-   Components: `POST /api/components`, `PUT /api/components/{id}`,
    `DELETE /api/components/{id}`, `POST /api/components/reorder`
    (position + topic moves).
-   Module meta: `POST /api/modules/intro`, `POST
    /api/modules/objectives`, `PUT /api/modules/objectives/{id}`,
    `DELETE /api/modules/objectives/{id}`.
-   Course list: `GET /api/programmes/{id}/courses` (grouped/ordered by
    level).
-   Planned: reference import/select, transcript ingest/segment,
    lesson-builder linkage, Moodle export endpoints.

## Front-end behaviours (module view)

-   Stack view: collapsible cards (module LOs, intro, topics,
    additional components).
-   Grid view toggle: hides stack, shows table (read-only now).
-   Add component modal: choose type, name, learner time; creates card
    with chip, number, notes; drag/drop enabled.
-   Drag/drop: between topics and additional bucket; renumber; recalc
    times; persist order to API.
-   Learner time: topic = sum of its components; module = sum of all
    lists; course/programme rollup planned.
-   Sidebar: module badges; level grouping; truncation for long labels.
-   Typography/spacing: consistent across pages; truncation to keep text
    inside cards.
-   Approvals: login-based approvals/sign-offs for scoping, HLP, module
    plans, and final content (future).

## UX/interaction requirements (expanded)

-   Grid view: sticky header, zebra rows, padding, number pill; future
    editable with save-back to data model.
-   Inline saves: avoid full page reloads; consistent toasts and error
    handling.
-   Empty states: first component in empty topic; no components overall;
    hints visible and dismissed when populated.
-   Editing flows: topic/component names, notes, times; objective
    edits/adds without page reload (future).
-   Zoom: course ↔ module via wheel and +/− controls; max zoom jumps to
    selected module; − returns to course.

## Non-functional requirements (expanded)

-   Security: SSO (planned), RBAC, least privilege, input validation,
    CSRF protection, audit trail for edits/deletes (future), feature
    flags for integrations.
-   Accessibility: WCAG; keyboardable modals/buttons/grid; focus states;
    contrast; ARIA labels; DS review.
-   Performance: responsive pan/zoom; efficient reorder saves; indexed
    queries; pagination/virtual lists for large datasets (future);
    debounce/throttle where needed.
-   Reliability: optimistic UI + retry; graceful errors; background jobs
    for heavy tasks (transcripts); error reporting.
-   Observability: structured logging (API calls, reorders, save
    failures); basic metrics (latency/error rates); plan for SLOs.
-   Privacy/governance: UC data handling; transcript/media storage
    policy; logging aligned with DS.
-   Approvals: role-based, login-tied approvals/e-signatures for key
    milestones (scoping, HLP, module plans, final content).

## Dependencies and services

-   FastAPI app; SQL (SQLite dev, Postgres target); static assets
    (CSS/JS).
-   External (planned): reference parser, transcription/cleanup service,
    lesson builder/exporter, Moodle API/SCORM ingestion; object storage
    for media/transcripts.
-   Hosting: containerised; CI/CD for linting/tests/migrations; backups
    and migration strategy.
-   Architecture stance: API-first modular (aligning with existing
    specialised services per architecture docs), not a monolithic super
    app; shared schema/contracts where needed.

## Roadmap (technical milestones, table)

| Date / Phase | Scope (technical) | Deliverables | Resourcing (assumed) |
| --- | --- | --- | --- |
| **Nov 2025 — Foundation** | Confirm methodology; align on architecture (API-first modular vs super app); role/auth model for approvals; refresh UX spec; DS engagement kick-off | Agreed approach, decision log, updated specs, DS meeting notes | Developer 2.0, UX 0.5, QA 0.25, DS liaison |
| **Dec 2025 — Core stabilise** | Grid view polish; label consistency; persistence edge cases; rollups to course/programme; UX tidy; sign-off workflow design; truncation fixes | Demo-ready module stack/grid; rollups; approval flow design | Developer 2.0, UX 0.5, QA 0.25 |
| **Jan 2026 — Integrations setup** | Reference/readings selection from in-app data; content-assist hooks; authZ guards; DS security/accessibility review; asset library linkage plan | Integration stubs/contracts; secured endpoints; DS actions; asset plan | Developer 2.0, UX 0.5, QA 0.25, DS support |
| **Feb 2026 — Workflow complete** | Transcript connector; lesson builder linkage; Moodle export path; grid view persistence/editable; approval flows live | End-to-end plan → content → export demo; grid saves; approvals | Developer 2.0, UX 0.5, QA 0.5, DS support |
| **Mar 2026 — Prototype ready** | Performance hardening; dashboards/rollups; pilot data; asset hooks for media/animation into lesson builder; architecture rec validated | Prototype for pilot; reporting; asset linkage; architecture decision confirmed | Developer 1.5, UX 0.25, QA 0.5, DevOps 0.25 |

## Open items / risks

-   Grid view read-only; need persistence of edits.
-   Objective add flow reloads page; could be inline.
-   Auth/SSO and fine-grained permissions pending DS scheduling.
-   Large datasets may require pagination/virtualisation.
-   Integration latency/availability: async jobs, retries, feature
    flags.
-   Data migration to Postgres for production readiness.
