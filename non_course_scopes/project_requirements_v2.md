**Project requirements v2 (expanded)**

## Course Development Platform (CDP)

### Executive summary

The CDP is replacing document-heavy, disconnected workflows with a
single visual, data-driven platform for programmes, courses, modules,
topics, and components. It now delivers zoomable canvases, drag/drop,
timing rollups, module objectives with CLO mapping, module
introductions, typed components with notes and learner time, and a grid
view for rapid editing. The next step is to integrate adjacent tools
already built (referencing engine, transcript cleaner/segmenter,
content design assistants, Rise-like lesson builder with Moodle
export), giving staff an end-to-end experience from planning through
delivery.

### Audience and intent

-   Dean FLD, Associate Dean Academic: visibility, investment, and risk
    view.
-   Curriculum & Learning Developers: day-to-day workflow and quality.
-   Efficiency board: cost/time reduction and adoption outcomes.
-   Digital Services (DS): security, accessibility, performance partnership.

### Objectives

-   One source of truth for programme → course → module → topic →
    component (including learner time).
-   Reduce build/rework time; increase alignment (LOs ↔ objectives ↔
    components).
-   Make compliance and accessibility default (UC standards, security,
    WCAG).
-   Integrate specialist tools (referencing, transcript/lesson
    tooling) into a single UX and data model.
-   Provide leadership visibility on progress, risks, and timing totals.

### Methodology

We will use an **iterative, timeboxed Rapid Application Development
(RAD) approach**:

-   Short cycles: design → build → test → demo, showing visible
    increments each month.
-   Continuous user involvement: CLDs/LDs/SMEs review each increment.
-   Frequent integration: UI, API, and data model stay aligned; integrate
    adjacent tools early via stubs/contracts.
-   Lightweight but current documentation: this v2 requirements, tech
    v2, and a decision log.
-   Governance: decisions logged; approvals tied to roles; Digital
    Services engaged early for security/accessibility.

### Decision-making (key decisions and suggested owners)

| Decision | Suggested decision maker(s) |
| --- | --- |
| Methodology selection and roadmap dates | Project lead with FLD leadership and Digital Services consulted |
| Architecture (API-first modular vs. super app) | Technical lead with Digital Services; endorsed by Dean/Associate Dean Academic |
| Integration prioritisation (references, transcript, lesson builder) | Project lead with FLD leadership |
| Role/permission model and sign-off points | Project lead with FLD leadership; Digital Services for auth/security |
| Resource allocation | Dean/Associate Dean Academic with Efficiency board |
| Approval workflow scope (scoping, HLP, module plans, final sign-off) | FLD leadership with Programme/Course coordinators |
| Asset library approach (media/animation) | Project lead with Media Production and Technical lead |

### Current state (Nov 2025)

-   Programme view: courses grouped/sorted by academic level.
-   Course view: modules listed in sidebar; zoom to module; ordering and
    truncation polish.
-   Module view:
    -   Module learning objectives with CLO mapping; add/update/delete.
    -   Module introduction editable.
    -   Topics with notes; components within topics (and additional
        components bucket) with type chips, numbers, notes, learner
        time, drag/drop, delete, add via modal.
    -   Learner time rollups (topic, module); colored chips per type;
        pill badges.
    -   Grid view toggle (read-only today) for quick tabular edits.
-   Backend: APIs for components CRUD/reorder, module intro/objectives;
    seeded demo data (Bachelor of Arts modules/topics/components).

### What’s next (product scope)

-   Stabilise module grid view (nice, organized layout; editable in
    future).
-   Inline saves with consistent toasts (no full reloads).
-   Edge cases: empty lists, first component in a topic, reorders,
    deletions.
-   More reporting: learner time totals roll up to course/programme.
-   UX polish: typography consistency, spacing, hover states, truncation
    safety.

### Integrations (high-level touchpoints)

| Integration | What it does | Where it shows up |
| --- | --- | --- |
| Referencing/reading-list | Use in-app reference data (no doc import) to produce HTML for course references and module readings; export to Moodle | Add-component flow (select references), export step |
| Content design assistants | Draft module intro, objectives, topic/component notes; user accepts/edits | Module intro/objectives/cards |
| Lecture transcription cleaner/segmenter | Ingest video, transcribe, clean, propose segments mapped to topics/components | Topic/component add/edit; transcript mapping |
| Lesson builder (Rise-like) with Moodle export | Author lessons aligned to components; store links/IDs; export SCORM/HTML into Moodle | Component details; export/publish |

### Deliverables (near to mid-term)

| Area | Deliverable |
| --- | --- |
| Module experience | Stack + grid views, consistent labels, drag/drop persistence, timing rollups |
| Integrations | Stubs/contracts for references, content assist, transcript cleaner, lesson builder/export |
| Reporting | Time totals at topic/module/course/programme (baseline) |
| Security/accessibility | Review with Digital Services; SSO/role model defined |
| Demo data | Seeded journeys (e.g., ARTS102) |
| Approvals | Login/role-based sign-offs with e-signature capture for scoping, High Level Plan, module plans, final content |

### Out of scope (for this phase)

-   Full LMS authoring; only link/export to Moodle.
-   Full-blown analytics; basic rollups only.
-   Enterprise SSO rollout (depends on Digital Services schedule); we
    can stage behind a feature flag/environment.

### Stakeholders and resourcing (assumptions)

| Area | Assumption |
| --- | --- |
| Core team | 2× Developers, 0.5× UX Designer, 0.25× QA Analyst, 0.25× DevOps Engineer over 3–4 months |
| Partners | Digital Services for security/accessibility/auth; Media Production for asset library |
| FLD/CLD | Design review, workflow signoff, and pilot evaluation time |

### Roadmap with dated milestones (resource-assumed)

| Date / Phase | Scope highlights | Deliverables | Assumed resourcing |
| --- | --- | --- | --- |
| **Nov 2025 — Foundation** | Confirm methodology; align on architecture (API-first vs super app); role/auth model for sign-offs; refresh UX spec; DS engagement kick-off | Agreed approach, decision log, updated specs, DS meeting notes | Developers 2.0, UX Designer 0.5, QA Analyst 0.25, Digital Services liaison |
| **Dec 2025 — Core stabilise** | Grid view styling; “Learner time” consistency; persistence edge cases (empty lists, first add, reorder/delete); course/programme time rollups; UX tidy (spacing, badges, hover/focus); sign-off workflow design | Demo-ready module stack/grid; rollups; sign-off flow design | Developers 2.0, UX Designer 0.5, QA Analyst 0.25 |
| **Jan 2026 — Integrations groundwork** | Reference/readings selection from in-app data (no doc import); content design assistant hooks (intro/objectives/notes drafts); Digital Services security/accessibility review; authorization guardrails; asset library linkage plan | Integration stubs/contracts; Digital Services actions; secured endpoints; asset library plan | Developers 2.0, UX Designer 0.5, QA Analyst 0.25, Digital Services support |
| **Feb 2026 — Workflow completeness** | Transcript cleaner connector; lesson builder linkage; Moodle export path; grid view editable with save to model; e-signature/role-based approvals for scoping, HLP, module plans, final sign-off | End-to-end plan → content → export demo; approval flows live | Developers 2.0, UX Designer 0.5, QA Analyst 0.5, Digital Services support |
| **Mar 2026 — Prototype ready** | Performance hardening; dashboards/rollups; pilot data sets; asset library hooks for media/animation into lesson builder; architecture recommendation enacted | Working prototype for pilot; reporting; asset linkage; architecture decision validated | Developers 1.5, UX Designer 0.25, QA Analyst 0.5, DevOps Engineer 0.25 |

### Non-functional expectations

-   Security: SSO/role-based access, least privilege, input validation,
    auditability.
-   Accessibility: WCAG-aligned; keyboardable modals/grid; focus states;
    contrast; Digital Services review.
-   Performance: responsive UI, efficient position updates, indexed
    queries; avoid page reloads.
-   Reliability: graceful errors, optimistic UI with retry; feature
    flags for integrations.
-   Privacy/governance: UC data handling, media/transcript storage
    considerations, logging in line with Digital Services guidance.

### Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Integration complexity | Define contracts early; stub first; feature-flag rollout; API-first architecture |
| Data consistency across views | Single source of truth; API-based saves; regression tests; seeded QA data |
| Accessibility/security gaps | Early Digital Services partnership; checklists; gating; WCAG review |
| Adoption/change fatigue | Align UX with LD workflow; demos with real data; phased rollout; training |
| Performance on large datasets | Seeded large-course tests; pagination/virtual lists; indexed queries |
| SSO/auth delays | Use environment/feature flags; temporary local auth for pilot; coordinate Digital Services schedule |

### Success criteria

| Area | Measure |
| --- | --- |
| Adoption | Positive pilot feedback (LD/SME) on speed/clarity; day-to-day use |
| Efficiency | Reduced rework vs Word-based process; faster plan→publish cycle |
| Data/UX quality | Stable persistence (adds/moves/deletes); accurate time rollups; truncation safe |
| Integration | At least one flow demonstrated: reference export, transcript-to-lesson mapping, lesson export |
| Compliance | Digital Services signoff on security, accessibility, and performance baselines |

### Open follow-ups

-   Finalise resource allocation and Digital Services availability for
    Nov–Mar milestones.
-   Decide on SSO rollout timing and environments.
-   Confirm priority order for integrations (reference vs transcript vs
    lesson builder) for August–September.

## Stakeholders

| Name | Role | Interest |
| --- | --- | --- |
| Mick Grimley | Dean FLD | Sponsorship, investment, adoption |
| Associate Dean Academic | Academic governance | Alignment with academic standards |
| Curriculum & Learning Developers | Primary builders | Daily workflow, quality, compliance |
| Efficiency board | Oversight | Cost/time reduction, ROI |
| Digital Services | Security/accessibility/performance partner | SSO, WCAG, hosting, risk |
| Librarians/Reference support | Reading lists | Reference ingestion and export |
| SMEs/Academics | Content providers | Easier contribution, accurate capture |

## End users / beneficiaries

-   CLDs/LDs building programmes, courses, modules, topics, components.
-   SMEs/academics providing content via guided prompts or uploads.
-   Librarians integrating reference lists.
-   Leadership (Dean/ADA/Efficiency board) tracking progress/time.
-   Digital Services reviewing security, accessibility, performance.

## Deliverables (expanded)

-   Visual canvases (programme, course, module) with zoom/pan,
    drag/drop, persistence.
-   Module objectives with CLO mapping; module introduction; topics;
    typed components with notes and learner time; additional components.
-   Grid/table view at module level; toggle with stack view.
-   Timing rollups: topic/module; (future) course/programme.
-   Integration stubs/contracts: referencing, content assist, transcript
    cleaner, lesson builder/export.
-   Sample data: Bachelor of Arts programmes/courses/modules/topics/
    components populated for demo.
-   Reporting foundations: rollups; (future) dashboards.
-   Security/accessibility plan with DS; SSO/authZ design.

## Functional requirements (expanded)

### Programme

-   Group courses by academic level; allow horizontal scanning by level.
-   Click/zoom to course; retain context/back-navigation.
-   Show code/name/level; truncate long names cleanly.

### Course

-   Modules displayed horizontally with drag/drop; badges numbered.
-   Sidebar module list with active highlighting; hide “Modules” label
    when nav collapsed.
-   Zoom controls: + step zoom; at max zoom go to selected module; −
    returns to course. Mouse wheel behaves consistently.
-   Future: show course learner time rollup; module status indicators.

### Module (stack view)

-   Cards:
    -   Module Learning Objectives: list of objectives; map to CLOs;
        add/edit/delete; save without page reload (future).
    -   Module Introduction: free text; save.
    -   Topics: title, number, notes, learner time (auto sum of
        components); edit; reorder topics (future).
    -   Components: type chip (colored), number badge, title field,
        notes, learner time; add via modal (type/name/time), delete with
        confirm, drag/drop within/between topics and additional bucket;
        renumber; persist order; recalc times.
    -   Additional components: same model, topic_id null, counts toward
        module time.
-   Typography/spacing consistent with rest of app; truncation within
    topic/component lists so text stays in bounds.

### Module (grid view)

-   Toggle hides stack, shows table: Topic, Number, Component, Type,
    Notes, Learner time.
-   Styling: sticky header, zebra rows, padded cells, pill badge for
    number, column widths tuned.
-   Currently read-only; future editable with save to structured data.

### Integrations (workflow intent)

-   Referencing: import sources → generate HTML → select references when
    adding components → export to Moodle readings list.
-   Asset library: media/animation produced by media team stored in a
    shared library and selectable in the lesson builder.
-   Content design assistants: draft module intro/objectives and
    topic/component notes; accept/edit.
-   Transcript cleaner/segmenter: ingest video → transcript → cleaned
    segments mapped to topics/components → accept/edit.
-   Lesson builder + export: author lessons tied to components; store
    IDs/links; export SCORM/HTML into Moodle.

## Non-functional requirements (expanded)

-   Security: SSO (when enabled), RBAC, least privilege, input
    validation, CSRF protection, audit trail (future).
-   Accessibility: WCAG; keyboardable modals/grid; focus states; color
    contrast; ARIA labels; DS review.
-   Performance: responsive pan/zoom; efficient reorder saves; indexed
    queries; pagination/virtual lists for large datasets (future).
-   Reliability: optimistic UI + retry; graceful error states; feature
    flags for integrations; background jobs for heavy tasks.
-   Privacy/governance: UC data handling; transcript/media storage
    policy; logging aligned with DS.

## Change management and rollout

-   Phased: demo → pilot (one programme) → broader rollout.
-   Training: short how-tos for CLDs/LDs; SME quickstart; librarian
    reference steps.
-   Support: known-issues playbook; DS escalation for auth/security.
-   Comms: milestone/risk updates to Dean/ADA/Efficiency board.

## Measures of success (expanded)

| Area | Measure |
| --- | --- |
| Adoption | % modules built in CDP; active LD/SME users |
| Efficiency | Reduced rework cycles; time from module plan to publish; reorder/update speed |
| Alignment/quality | Objectives mapped to CLOs; % components with notes/times; fewer compliance fixes |
| Integration | At least one reference export, transcript mapping, lesson export demonstrated |
| Reliability/UX | Low save error rate; positive UX scores; accessibility checks passed |

## Context and problem statement

-   Current state relies on Word templates, email, and ad hoc tools
    (Monday, SharePoint). This creates duplication, slow approvals, and
    inconsistent data across programme/course/module/topic levels.
-   Specialist tools (referencing, transcript cleanup, lesson
    authoring) exist but are siloed; integration is manual.
-   Compliance (UC standards, accessibility) is enforced after the fact,
    increasing rework.
-   Leadership lacks live visibility on progress, risks, and learner
    time totals.

## Detailed scope (what we are building)

### Functional scope overview (at a glance)

| Area | Key capabilities |
| --- | --- |
| Programme | Pan/zoom canvas; courses grouped by academic level; click/zoom to course; truncated long names |
| Course | Modules laid out with drag/drop reorder; sidebar module list; zoom controls (+/−, wheel); truncation for long titles |
| Module (stack) | Module LOs with CLO mapping; module intro; topics with notes and learner time; typed components with notes/time, drag/drop, delete/add; additional components bucket; rollups |
| Module (grid) | Table view of topics/components/type/notes/learner time with number badge; toggle from stack; read-only now, editable later |
| Approvals | Login/role-based approvals with e-signature capture for scoping, High Level Plan, module plans, final content |
| Integrations | References (in-app data → Moodle), content assist drafts, transcript cleaner/segmenter, lesson builder + export; asset library linkage for media/animation |

### Programme level

-   Canvas with panning/zoom; courses grouped and ordered by academic
    level (rows/lines by level).
-   Course tiles: code, name, level, status; click/zoom to course view.
-   Future: progress indicators per course (e.g., % modules complete,
    timing totals).

### Course level

-   Module tiles laid out horizontally with drag/drop reorder; numbered
    badges; truncation for long titles.
-   Sidebar module list (click/zoom to module); module badges; hide
    “Modules” label in collapsed nav; consistent icon sizing.
-   Zoom controls: mouse wheel and buttons; max zoom jumps to selected
    module; minus jumps back to course.
-   Future: course-level learner time rollup; status indicators.

### Module level (stack view)

-   Cards: Module Learning Objectives (CLO mapping), Module
    Introduction, Topics (with additional components bucket).
-   Objectives: add/update/delete; map to course LOs (multi-select);
    editable text; future inline saves without reload.
-   Introduction: editable textarea; save.
-   Topics: title, notes, learner time (sum of components), editable
    name/notes; drag/drop reorder (with numbering update).
-   Components: type (Lesson/Activity/Resource) chip, number, title,
    notes, learner time; add via modal; delete with confirm; drag/drop
    within/between topics and additional components bucket; numbering
    auto-updates; learner time rollups to topic and module.
-   Additional components: same component model without topic number;
    contributes to module learner time.
-   Typography/spacing: consistent with other pages; no monospace bleed.

### Module level (grid view)

-   Toggle from stack to grid; shows table of Topic, Component, Type,
    Notes, Learner time, with number badge.
-   Current: read-only; Future: editable with save to structured data.
-   Styling: sticky header, zebra rows, padding, pill badge for numbers,
    column widths tuned.

### Integrations (target experience)

-   Referencing/reading list:
    -   Import sources; generate HTML for course references and module
        readings.
    -   Select references when adding components; attach to components;
        export to Moodle.
-   Content design assistants:
    -   Draft module intro/objectives/topic notes/component notes;
        suggest, then accept/edit.
    -   Prompt templates aligned to UC standards.
-   Transcript cleaner/segmenter:
    -   Ingest lecture video; transcribe; clean; propose segments mapped
        to topics/components; allow accept/edit.
-   Lesson builder (Rise-like) + Moodle export:
    -   Author lessons tied to components; store IDs/links.
    -   Export SCORM/HTML into Moodle; keep references in CDP.

### Not in scope (now)

-   Full LMS authoring; we link/export.
-   Complex analytics; only timing rollups and basic progress
    indicators.
-   Enterprise SSO rollout (depends on DS timelines); can run behind
    feature flag.

## Functional requirements (detail)

-   Programme view
    -   Group courses by academic level; maintain order.
    -   Zoom/click into a course; back navigation preserved.
    -   Show course code/name/level; truncate long names.
-   Course view
    -   Display modules horizontally; reorder by drag; update numbering.
    -   Sidebar modules list with badges; active module highlighted.
    -   Zoom controls: + step zoom; at max zoom jump to selected module;
        − to exit to course.
-   Module view (stack)
    -   Module LO card: list of objectives with CLO mapping; add new;
        edit text; check/uncheck mappings; delete; save.
    -   Module intro card: free text; save.
    -   Topics list: show number, title, notes; learner time = sum of
        components; edit (existing modal/inline patterns).
    -   Components per topic/additional bucket:
        -   Add component modal (type, name, learner time).
        -   Type chips color-coded; number badge; title field; notes;
            learner time; delete with confirm.
        -   Drag/drop within/between lists; renumber; persist order;
            recalc times.
    -   Learner time rollups: topic sums, module sum (including
        additional components); course/programme rollups (future).
-   Module view (grid)
    -   Toggle button; hide stack, show grid.
    -   Grid rows show topic, number, name, type, notes, learner time.
    -   Styling: sticky header, zebra rows, pill number.
    -   Future: edit/save back.

## Non-functional requirements (detail)

-   Security: SSO (when enabled), role-based access; least privilege;
    input validation; CSRF protection; audit trail for edits/deletes
    (future).
-   Accessibility: WCAG; keyboardable modals and grid; visible focus;
    color contrast; ARIA labels; DS review.
-   Performance: responsive panning/zoom; efficient reorder saves;
    indexed queries; avoid full reloads; consider pagination/virtual
    lists for large datasets.
-   Reliability: optimistic UI with retries; graceful errors; feature
    flags for integrations; background jobs for heavy tasks (transcripts
    etc.).
-   Privacy/governance: UC data handling; transcript/media storage
    locations; logging aligned with DS policy.

## User journeys (illustrative)

-   CLD builds a module:
    1.  Zoom to course; select module from sidebar.
    2.  Add module objectives mapped to CLOs; write intro.
    3.  Add topics, notes; add components via modal (type/name/time).
    4.  Drag to reorder; see learner time rollups.
    5.  Toggle grid to review; export references to Moodle (future).
-   SME uploads lecture:
    1.  Upload video; transcript cleaner proposes segments.
    2.  Map segments to topics/components; accept/edit.
    3.  Lesson builder link-out to author; return link stored; export to
        Moodle (future).
-   Librarian/Reference assistant:
    1.  Upload/source references; app generates HTML.
    2.  CLD selects references when adding components; appears in
        readings list (future).
-   Leadership:
    1.  View progress across programmes; see timing totals; identify
        risk areas (future dashboards).

## Data and model considerations

-   Keep a single source of truth for numbering, ordering, and times.
-   Component position drives numbering; custom numbering optional in
    future.
-   Learner time stored per component; rollups computed; overrides
    possible later.
-   Module objectives store CLO mappings (ids and/or numbers); course
    LOs maintained at course level.
-   Additional components (non-topic) stored with null topic_id.
-   Support future custom fields for integrations (e.g., reference IDs,
    lesson builder IDs, transcript segment IDs).

## Governance, roles, and permissions (outline)

-   Roles: Admin, Developer, Curriculum/Learning Developer, SME,
    Reviewer, Viewer (future refinements possible).
-   Permissions (future refinement): create/edit/delete
    modules/topics/components; manage objectives/intro; reorder;
    approve; import/export references; trigger transcript jobs; link
    lessons.
-   E-signature/approval: login-based approvals for scoping, high-level
    plan, module plans, and final content sign-off.
-   Audit: record who added/edited/deleted components/objectives/intro
    (future requirement).

## Dependencies and assumptions

-   Digital Services availability for security/accessibility reviews and
    SSO guidance (Nov–Mar timeline).
-   Meeting with Digital Services representative planned ASAP to align
    integration and security/accessibility expectations.
-   External services available or stubbed: reference parser, transcript
    service, lesson builder/exporter, Moodle API/SCORM endpoint.
-   Database migration to Postgres for production; backups and migration
    scripts.
-   CI/CD in place for linting/tests/deploys.

## Architecture recommendation

After reviewing the architecture notes in `documentation/architecture/`
(multiple specialised services: extractor, designer API/frontend,
SCORM generator, asset storage, transcript/processing pipeline), the
recommendation is **API-first modular** rather than a single “super
app”:

-   Keep specialised tools loosely coupled via APIs; avoid rewrites.
-   Use a single shared schema/contract where needed (course/module
    structures) but allow independent deployment/versioning of services.
-   Provide a coherent UX “shell” that calls these services rather than
    merging codebases.
-   Simplifies integrating existing referencing, transcript, and lesson
    builder tools while containing risk.

## Rollout and change management

-   Phased rollout: demo → pilot (one programme) → broader adoption.
-   Training: short videos and job aids for CLDs/LDs; quickstart for
    SMEs; reference for librarians.
-   Support: designated channel; playbook for common issues; escalation
    path to DS for auth/security.
-   Communication: regular updates to Dean/ADA/Efficiency board on
    milestones and risks.

## Measures of success (detailed)

| Area | Measure |
| --- | --- |
| Adoption | % modules built in CDP; daily/weekly active LD/SME users |
| Efficiency | Reduction in rework vs Word baseline; time from module plan to publish; time to reorder/update modules |
| Quality/alignment | Objectives mapped to CLOs; proportion of components with notes and learner time; fewer manual compliance issues |
| Integration | At least one successful reference export, transcript mapping, and lesson export demonstrated |
| Reliability/UX | Low error rate on saves; positive UX feedback on module/grid views; accessibility checks passed |

## Risk register (expanded)

-   SSO/Auth delays → use environment/feature flags; temporary local
    auth for pilot; coordinate Digital Services schedule.
-   Integration delays (reference/transcript/lesson) → stub endpoints
    and UI; feature flag; contract-first design.
-   Data inconsistency across views → single source of truth, API
    persistence, regression tests, seed data for QA.
-   Accessibility gaps → early audit with DS; enforce design tokens;
    keyboard/focus testing.
-   Performance on large datasets → test with seeded large courses;
    consider pagination/virtual lists; index positions.
-   Change fatigue/adoption → involve CLDs in design; pilot with real
    courses; show timing rollups value.

## Roadmap detail and resourcing (restate with tasks)

-   Nov 2025 (Stabilise)
    -   Grid view polish; label consistency; truncation fixes.
    -   Persistence edge cases (empty list, first add, reorder/delete).
    -   Course/programme time rollups; tests.
    -   UX tidy: spacing, badges, hover/focus states.
    -   Resources: Developers 2.0, UX Designer 0.5, QA Analyst 0.25.
-   Dec 2025 (Integrations setup)
    -   Contracts + stub UI for references, content assist.
    -   Security/accessibility review; authZ guardrails.
    -   Resources: Developers 2.0, UX Designer 0.5, QA Analyst 0.25, Digital Services support.
-   Jan 2026 (Workflow complete)
    -   Transcript connector; lesson builder linkage; Moodle export
        path.
    -   Grid view editable/persistent.
    -   Resources: Developers 2.0, UX Designer 0.5, QA Analyst 0.5, Digital Services support.
-   Feb–Mar 2026 (Operational prototype)
    -   Dashboards; roles/permissions; audit; performance tuning;
        rollout-ready prototype.
    -   Resources: Developers 1.5, UX Designer 0.25, QA Analyst 0.5, DevOps Engineer 0.25.

## Appendix: definitions

-   CLO: Course Learning Outcome.
-   Module objective: statement mapped to CLOs for the module.
-   Topic: grouping of components within a module.
-   Component: Lesson/Activity/Resource with name, notes, learner time,
    order, and type.
-   Additional components: module components not tied to a specific
    topic.
