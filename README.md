# TrekNow

A single-organization trekking website built with Flask, Flask-Login, SQLAlchemy, SQLite, Jinja2, Bootstrap, CSS and vanilla JavaScript.

Visitors compare upcoming treks. Customers save favourites and reserve places for themselves and guests. Staff see assigned treks, participants and offline payments. Admin manages departures, assignments, staff approvals, customer access, bookings and refunds.

## Try the portfolio demo

From the repository root on Windows, run the following commands.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python demo.py
```

Open [the demo](http://127.0.0.1:5088/). Choose Get started, register with fictional details, sign in and select a trek. Save it, book a place and check the booking history. The seven sample departures and any demo account changes exist only in memory. Stop the process with Ctrl+C.

## Local development

See [setup and migrations](docs/DEVELOPMENT_SETUP.md) before starting with an existing database. Use `python app.py` for a persistent local installation and `python -m pytest -q` for isolated regression tests.

Read the [specification](docs/MASTER_SPECIFICATION.md), [checklist](docs/IMPLEMENTATION_CHECKLIST.md) and [progress tracker](docs/PROGRESS.md).

The existing [Render site](https://trekking-management-application-sjfe.onrender.com/) tracks the prior release. The entry point remains `gunicorn app:app`. Integration into main and deployment require explicit approval. Review SQLite persistence before release.

[DC-Hub753](https://github.com/DC-Hub753/Trekking-Management-Application)

## Refinement preview

The private three-role preview runs on http://127.0.0.1:5090/login and can be restarted with python -m instance.preview. Its credentials and seed setup are ignored by Git. The portable demo.py remains credential-free. Management tables support search, filters, sorting, pagination and detail actions. Cover uploads require Pillow, accept JPEG/PNG/WebP up to 5 MB, and save resized WebP under ignored instance/covers/. Back up this directory alongside SQLite. Default scenery is representative generated artwork. Upload verified destination photographs for exact locations.

Apply revision 0004 to a verified local database copy using the migration instructions before starting app.py. New payment fields do not invent historical paid amounts. Offline payment preferences are independent of verified payment recording. Review local changes before approving main integration or deployment.

## Round 2 review

Use http://127.0.0.1:5092/login for the latest private demo. Restart it with python -m instance.preview. The same local demo logins remain outside Git. Sample data includes pending and rejected submissions, professional staff profiles, group bookings and affordable local treks.

Revision 0005 adds professional staff fields, review state, assignment history and reason fields. It preserves all published treks as Approved and retains existing assignments. Back up SQLite and instance/covers/, rehearse on a copy, then follow the existing migration commands. There is no production migration authorization.

Staff-created treks require admin approval. Authorship survives unassignment but does not grant operational access. The current assignment controls booking/customer/payment access. Ten-digit phone validation applies to registration and updates, while existing incomplete records stay intact.

Destination assets are in static/destinations/. sources.json records the Commons source, author, license, original file and transformations. The /photo-credits page links every source and license. Adapted images retain their stated Creative Commons license. Existing uploaded covers are preserved. Unknown destinations use neutral-cover.svg. The original trail.png hero is used only by the landing hero.

Admin can now select approved, active staff directly in the trek management table for approved, unassigned treks and confirm using the shared dialog. Existing assignment permissions and history are reused.

Private administrator setup is documented in [ADMIN_CREDENTIALS.md](docs/ADMIN_CREDENTIALS.md). Use hidden console prompts locally and Render Environment fields for production. Revisions 0006–0007 enforce a single admin and apply an intentional ADMIN_CREDENTIALS_REVISION once at production startup after an approved release.

## Install TrekNow

The latest private preview runs at http://127.0.0.1:5093/login. Start it with `python -m instance.preview`. Open the homepage in Chrome or Edge and use the address-bar Install TrekNow icon or the browser's install menu. The app opens in its own standalone window with forest-green branding and logo-based icons. On compatible mobile browsers, use Install app or Add to Home Screen. Installation depends on browser support and user engagement. HTTPS is required outside localhost and loopback addresses; a phone visiting a plain HTTP LAN address is not an installation test.

Only a generic offline screen and four application icons are stored by the service worker. Authentication pages, CSRF tokens, customer records and staff/admin pages are never stored in its cache. Dynamic responses use `Cache-Control: no-store`. All bookings, payment recording, authentication and database actions require a working connection to the server. Writes are never queued for later submission. The application does not provide offline access to reservations or private data. After a failed submission, reconnect and check the existing record before retrying.

Run `python -m pytest -q` for Flask regression tests and `node tests/pwa_worker.test.cjs` for the dependency-free service-worker behaviour check (Node is only a test tool, not an application dependency). Verified locally with Chrome's native Install icon and a standalone app window, plus an offline navigation test with the demo server stopped. Physical Android/iOS installation remains unverified. No deployment has been performed. Browser installation references are [Chrome's manifest guidance](https://developer.chrome.com/docs/lighthouse/pwa/installable-manifest) and [MDN's installability guide](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable).
