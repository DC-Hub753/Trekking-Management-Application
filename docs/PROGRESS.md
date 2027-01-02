# TrekNow | Development progress

## Checkpoint and scope revision

Verified clean main at a3008e4, all 32 tracked files and existing local identity. Created a verified full-history bundle and a matching SQLite backup under ignored instance/baseline-a3008e4/. Tagged baseline-a3008e4. Integrated the supplied foundation on development at 0cbb8e8 with 23 passing tests.

Migration baseline 20d8f77 passed 26 tests. Two upgrades of an in-memory backup preserved all four rows in five tables. The original database was unchanged.

The portfolio specification replaces the commercial roadmap. Keep the existing role modules and one staff assignment per trek. The historical plan remains in Git. No changes to main or Render.

## Portfolio implementation on development

- Revised the roadmap in 7b8e8fa. Added public search and details, customer profiles, passwords, wishlist, price snapshots and atomic individual booking in 39e0423. The suite reached 29 passing tests including the final-place race.
- Rehearsed 0002 twice on a copy. All original field values matched. The persistent local development database uses ignored instance/development.db via .env. The original instance/trekking.db and the baseline backup remain unchanged.
- Added validated trek forms, staff approval, single assignment, account blocking and restoration, scoped participant views, admin totals and offline payment status. Only admin can record refunds. Prices are whole INR. Booking and cancellation close on the start date in India.
- Integrated the supplied logo unchanged and a generated landscape. Browser checks covered the desktop home and customer dashboard plus a 390-pixel viewport, navigation, registration, login, wishlist, booking confirmation and history. Fixed a signed-in static asset error and verified the logo loaded on the dashboard and booking history.
- Regression checkpoints reached 32 tests for operations, 33 after static asset isolation and 35 after account throttling and access controls. Staff and admin workflows were tested with Flask's client. Physical devices, additional browsers and full accessibility review remain outstanding.
- Local work only. Main, remote refs and Render remain untouched. The demo uses fictional sample listings. The production storage decision remains open.

## Individual and group reservation refinement

- Added participant names and ages, the account holder as first participant, live group totals and full cancellation. The stored price remains the per-person fee at booking. Customers, assigned staff and admin see totals, payment status and the appropriate roster.
- Verified the private development backup under instance/before-groups-34abfd8.db. Rehearsed revision 0003 twice on a separate copy, then upgraded instance/development.db. All four original rows across six application tables compared equal. A separate migration test exercised a paid individual booking. The original trekking.db hash still matches the baseline.
- Updated the minimum password length to eight. The browser rejected seven and accepted eight. Sticky navigation, desktop sidebars and mobile menus were checked in the in-app browser, including a 390 px viewport. A two-person test at ₹249 showed ₹498 and cancelled as a single reservation. Staff and admin views showed three participants and ₹19,500 for a paid sample group.
- The private in-memory preview on port 5089 includes 11 sample treks, four day walks from ₹249 to ₹699 and 24 seeded bookings. Local account setup stays outside version control. Browser test bookings can also appear in demo history. The public repository demo remains credential-free.
- All 40 automated tests passed. These cover simultaneous groups competing for limited places and duplicate submissions from the same account. No main integration, push or deployment. Additional physical-device and cross-browser review remains open.

## Final refinement workstream

Checkpoint checkpoint-before-final-refinements-9c5bd29 and verified instance/checkpoint-9c5bd29.bundle created before changes. Revision 0004 adds covers, staff creator, rejection and offline-payment fields. Two upgrades of a rehearsal copy and development DB preserved all original column values. Original trekking.db unchanged.

Added compact booking, trek and account tables, 20-row pagination, filters and detail pages; staff creation and cover uploads; full/20% advance preference with verified amount recording and admin refunds; toasts, active navigation and simple actual-data meters. The Pillow dependency validates and resizes uploads. Demo data remains private and in memory on port 5090. Representative generated mountain/local-hill scenes serve as fallbacks, not authenticated destination photos.

43 tests passed in the full final regression run. Browser checks confirmed admin pagination/detail amounts, staff navigation/create form, customer advance calculation (₹249 -> ₹50 initial, ₹199 remaining), and responsive cover presentation at 390 px. Broader browser/device verification and destination-specific asset selection remain review items. No main merge, push or Render deployment.

## Round 2 corrections

Created checkpoint-round2-697ded9 and verified instance/checkpoint-round2-697ded9.bundle before editing. Saved instance/before-round2-697ded9.db. Rehearsed revision 0005 twice on a separate copy, then upgraded development.db. Original column values compared equal. Original trekking.db remains hash-identical to baseline.

Downloaded and visually checked distinct Wikimedia Commons photographs for Vetal Tekdi, Nandi Hills, Nag Tibba, Sinhagad Fort, Ananthagiri Hills in Vikarabad, Dayara Bugyal, Goecha La, Hampta Pass and Valley of Flowers. Stored optimized WebP copies, metadata and a visible credits page. Replaced the About duplicate with a distinct licensed hikers photograph. Unknown destinations use a neutral placeholder and custom uploads retain priority.

Added strict phone/professional-field validation, staff editing/review, rejection reasons, private trek approval state, resubmission, assignment history and immediate unassignment revocation. Staff customer access is scoped to current assigned reservations. Updated booking cards and reason dialogs while retaining tables, search, capacity and payment logic. Added staff Help & FAQ.

Initial regression checkpoint passed 43 tests, then 54 after the first focused coverage. Final suite also includes blocked-staff removal, customer ownership, profile validation and published-trek migration tests. Browser checks covered public photos/About, admin submission approval, staff/customer details, Help & FAQ, booking/refund dialog layout and mobile registration. Browser validation rejected nine digits and accepted ten. The mobile review caught and corrected a wrapping +91 prefix. Physical-device and Safari/Firefox checks remain unverified. No push, main merge or Render deployment.

Final Round 2 evidence: 58 regression tests passed, followed by 17 focused checks after restricting private cover URLs. Verified the +91 prefix stays on one line at 390 px, the action group matches the edit form, pending treks hide inappropriate cancellation controls, and the staff registration and public pages have no page-wide overflow or missing image alt attributes in the checked views. These are limited accessibility checks, not a claim of full conformance. Preview refreshed on port 5091 with clean isolated sample data. Physical devices, Safari and Firefox remain unverified.

## Direct assignment from the admin trek table

Added an inline Assign Staff selector/action only for approved, unassigned treks. Choices exclude pending, rejected and blocked staff. The admin-only POST route rechecks eligibility and acquires the SQLite write lock before using the existing assignment/history helper. Stale submissions cannot replace an existing assignment. No schema or original database changes.

The relevant assignment, permission, phone and approval suite passed 24 tests. Browser verification confirmed a named selection, cancellation of the dialog, successful confirmation, and the assigned name replacing the control. Separate isolated preview runs on port 5092; the prior demo remains on 5091. This change is prepared for release review. Push, merge and deployment still require explicit approval.

## Private administrator configuration

Confirmed the existing Trekking-Management-Application Render service and audited only environment key names. ADMIN_USERNAME, ADMIN_PASSWORD and SECRET_KEY are present. No values were requested and no remote variables, database or deployments were changed.

Added hidden-input configure-admin commands and explicit environment synchronization preserving the existing account ID. Optional --demo saves only a hash and username in ignored instance/demo-admin.json for the isolated preview. Revision 0006 enforces one admin with unique/check constraints, refuses multiple existing admins without removal, and was rehearsed twice on a copy before updating the local development copy. All original column values and administrator IDs compared equal. Original trekking.db unchanged.

Focused tests cover private prompts, output redaction, hash storage, unchanged account ID, idempotency, invalid input, missing environment values, duplicate admins and safe refusal of an inconsistent legacy database. Preferred credentials still require direct private entry by the user. Production activation remains pending release approval. The current free service has no Shell; revision 0007 tracks ADMIN_CREDENTIALS_REVISION so approved startup can update the existing account once without a paid service or repeated password resets.

Administrator configuration verification completed with 77 regression tests, including private entry and revision-controlled production rotation. The final migration rehearsal preserved original values and account IDs. Preferred values remain pending private user entry; no production configuration or account was changed by the assistant.

## Progressive Web App

Added public manifest, root-scoped service worker, logo-based standard/maskable/touch icons and a static branded offline page. Existing Flask stack, website layout, routes and database schema remain intact. The worker stores only the generic offline HTML and four icons. Navigation is network-first without persistence, other dynamic requests remain network-only, and POST requests are never intercepted or queued. All dynamic responses now explicitly use no-store, including anonymous authentication pages.

Verification passed 80 Python regression tests and the Node service-worker behaviour harness. Tests cover manifest/icon delivery, metadata on public/private pages, private-page caching prevention, offline fallback and pass-through writes/APIs. Chrome displayed its native Install TrekNow icon on the isolated port-5093 preview, and installation opened a separate branded standalone window without a visible tab strip or address bar. The icon appeared in the app title bar. A separate Chromium browser check stopped the isolated server and followed Sign in; only the generic offline screen and logo appeared. The demo was restored afterwards. Physical mobile installation, Safari installation and HTTPS production behaviour remain unverified. No push, main merge or deployment.

## Approved v1.0.0 portfolio release preparation

User approved deployment, main integration, GitHub rename and a v1.0.0 tag, then explicitly accepted ephemeral SQLite records/uploads on Render Free. Confirmed My Workspace and audited the original service and environment key names without reading secrets. The old service remains unchanged while preparing a separate branded candidate.

Saved and verified native SQLite backups of both local databases and a complete Git bundle under ignored instance/release-v1-backups/. Migration rehearsal upgraded a separate original-database copy twice through 0007, compared every original value and passed integrity/foreign-key checks. Original/development databases were not migrated or changed during release rehearsal.

Added a concise portfolio notice, shared credential-free public trek seed, strict production admin configuration and Render startup migration configuration. A recreated database gets one admin from private environment values and seven sample treks. No customer/staff demo logins are created. Pinned runtime dependencies in a clean ignored Python environment. All 83 regression tests passed, plus the service-worker harness. pip-audit reported one moderate Pillow ImageMath advisory with no published fix; the application never uses ImageMath and rejects TIFF, verified by a focused test. Details and caveats are in RELEASE.md. Mobile home/sign-in views at 390 px showed no page-wide overflow or broken images in the checked home view; the menu and notice remained usable. Live deployment, repository rename and final release tag remain pending.

## Final release follow-up — 2 January 2027

The owner verified the live branded deployment and explicitly approved removal of the global portfolio banner, main integration, repository rename and Render connection changes. The banner and its unused CSS were removed without switching off PORTFOLIO_MODE or changing database, admin or payment behavior. A separate snapshot of the deployed commit was used for verification: all 89 Python regression tests and the service-worker harness passed, including public-page and three-role dashboard checks for absence of the banner. The original local databases and backups were not accessed. The Blueprint configuration targets main with auto-deploy on commit; the existing service settings will be checked separately after release.
