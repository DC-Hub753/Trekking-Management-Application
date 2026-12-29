# TrekNow — implementation checklist

Refer to MASTER_SPECIFICATION.md for scope and acceptance rules. Do not treat this checklist as a completion claim.

- [x] Verify actual remote repository, current main commit, and exact source file hashes.
- [x] Retrieve read-only baseline source snapshot; inspect backend and templates; run baseline smoke checks.
- [ ] Confirm authenticated Git write access and existing local author identity; create baseline tag, development branch, then temporary feature branches. Back up real database before schema changes. Do not merge main without DC's approval.
- [x] Consolidate approved scope and identify workstreams.
- [x] First foundation patch: app factory, local/production key handling, safe admin bootstrap, CSRF, remaining mutation methods, active blacklist session enforcement; block deletion of historical treks, typed confirmation, allow cancelled bookings to be rebooked. Verify in isolated test DB.
- [ ] Foundations: modular blueprints + compatibility endpoints; migration baseline/existing SQLite schema import; environment/seed/testing docs, error handlers, session expiry and rate limiting, validation.
- [ ] Account workflows: unique email across roles, staff approval/rejection/reapply, admin-created staff, password policy/reset via SMTP, profile/settings/current-password checks, remember me and safe deletion; tests per role.
- [ ] Trek lifecycle: expanded migrated fields, galleries, itinerary, draft/publish, computed dates/slots/status, assignments, critical edits, deadline handling, history guards and concurrency tests.
- [ ] Reservations: pricing snapshots, group participants and emergency contact, wishlist, immediate confirmation, transactional capacity, rebooking, cancellation and completion lifecycle, offline status and refund authority; failure/concurrent requests.
- [ ] Staff/admin operations: scoped participant and booking views, attendance, assignment/reassignment, staff approvals/blacklists, payments, CSV exports, admin settings, simple analytics and recent activity; cross-role authorization tests.
- [ ] Brand assets from selected reference, palette and fonts, reusable components and confirmation/toast/validation, review actual representative screens with DC.
- [ ] Public website: immersive natural photo hero, navigation, all approved landing sections, discovery grid/list, filters, trek details, authentication, about/contact/FAQ/legal; accessible responsive tests.
- [ ] Customer portal: approved dashboard, bookings and multi-step flow, history tabs/details, profile, wishlist, support; accessibility/responsive/browser checks.
- [ ] Operational UI: shared sidebar, admin/staff dashboards, management tables/cards, charts, multi-step forms and mobile drawer; visual review.
- [ ] Migration rehearsals on representative copy; production storage and SMTP decisions; no paid services without approval. Dark theme only after primary interface stable.
- [ ] Full regression, critical browser workflows, cross-browser/device and WCAG target checks, concurrency, security and dependency review; record remaining issues.
- [ ] Documentation, README, screenshots, setup and architecture, release notes; DC accepts release; merge verified development into main and check Render URL. Establish rollback and stabilize.
