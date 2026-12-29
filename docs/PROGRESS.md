# TrekNow — development tracker

## 2026-12-29: first isolated workstream

Baseline: DC-Hub753/Trekking-Management-Application `main` at a3008e4b9fda36f1288ec8b0b374ebe71ba15b2e. All 32 tracked source files independently verified using their Git blob hashes. Public `main` only branch at inspection. GitHub branch creation returned HTTP 403; no remote branch, commit, tag, merge, or deployment was created. Direct Git HTTPS access reported a certificate chain problem; no bypass attempted. Workspace's Git author is not DC's local Git identity. Work remains an isolated source snapshot, not a Git clone. Real local and deployed DBs were not accessed or changed.

Baseline smoke test: public home, login, user registration and staff registration pages 200; anonymous dashboard redirects 302; admin login+dashboard 200; 29 URL rules. Existing book/cancel POST routes confirmed.

### Verified static findings
- Missing local SECRET_KEY causes registration/login 500. Production needed explicit failure on absent key.
- Delete, approve, blacklist staff/user, logout still GET; no CSRF protection.
- Existing authenticated blacklisted accounts not revoked; pending/rejected staff status access still needs full redesign.
- Existing booking duplicate test includes cancelled rows; rebooking impossible.
- Trek deletion can remove linked history; staff slots independently editable; no transactional capacity protection or deadline.
- Cross-role emails and profile validation incomplete; pending staff blocked at login; staff participants include cancelled bookings; admin booking rows display raw IDs; assignment accepts invalid trek/staff; invalid int/date inputs can fail; no schema migration path, pricing, group bookings or approved new fields yet.
- SQLAlchemy legacy query APIs produce deprecation warnings; Bootstrap CDN and UI are legacy, not approved TrekNow design.

### Foundation patch (isolated, unpushed)
- Factory with preserved app.py entrypoint; .env support, temporary random local key when absent, fail on missing production key, secure cookie config.
- Initial admin bootstrap does not add a second admin; existing credentials preserved. Initial production password at least 12 characters. Full password policy and concurrency-safe bootstrap pending.
- Flask-WTF CSRF on all existing POST forms; POST-only destructive and logout routes; typed DELETE check on server; interim plain typed input (custom reusable modal planned).
- Session re-check blocks blacklisted user/staff and unapproved staff (pending status portal planned next). Malformed session identity handled. History-safe trek deletion and rebooking after cancellation.
- Added regression tests using isolated temporary SQLite DBs, no production data. No database schema changes. No visual redesign yet.

### Next
- Establish genuine local Git access/identity, baseline tag, and development branch; transfer tested patch without modifying main.
- Migration setup and blueprint refactor, then transactional booking/expanded account workflows. Resolve SMTP and persistence before production release.

Test result: 23 passed using Pytest and Flask test client (including 7 mutation route cases, admin login, staff registration/approval/assignment, customer registration/booking/cancellation/rebooking, CSRF, revocation, historical deletion guard and app configuration). 26 warnings remain (primarily legacy SQLAlchemy APIs plus external pytest plugin deprecation). Browser automation not performed: Chromium executable is not installed in this environment. No claim of full regression or production readiness.
