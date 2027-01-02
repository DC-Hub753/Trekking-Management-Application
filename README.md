# TrekNow

A polished trekking platform portfolio built with Flask, SQLite, SQLAlchemy, Flask-Login, Jinja2, Bootstrap, custom CSS and vanilla JavaScript.

Visitors explore licensed destination photographs and compare treks. Customers save wishlists and reserve places for themselves and guests. Assigned staff manage treks, participants and simulated offline payment records. Admin reviews applications and trek submissions, controls assignments and accounts, and manages cancellations and refunds.

**Portfolio demonstration only.** Treks, reservations and payment records are fictional. The application does not sell real trips, collect money or operate a payment gateway. Use fictional contact details and a password you do not use elsewhere.

## Hosting and data

The approved deployment uses Render's free plan with SQLite and automatic GitHub deployments from main. Its filesystem is ephemeral. Accounts, bookings, payment records and uploaded covers can disappear after inactivity, restarts or deployments. Bundled destination photographs remain available because they are part of the source. This is an accepted portfolio limitation, not durable commercial hosting. See [Render's limitations](https://render.com/docs/free#local-files-lost-on-redeploy).

On a recreated database, migrations build the current schema, seven public sample treks are added, and the one administrator is recreated from private Render environment variables. No customer/staff demo credentials, private databases or local backup files are shipped. Existing records are preserved while that database remains available. Keep local databases and verified backups outside Git.

## Run locally

Use Python 3.13 and a virtual environment.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python demo.py
```

Open http://127.0.0.1:5088/ for a credential-free in-memory preview. Register fictional customer details to try booking. For a persistent local installation, use [setup and migration instructions](docs/DEVELOPMENT_SETUP.md). Configure preferred admin credentials privately using [ADMIN_CREDENTIALS.md](docs/ADMIN_CREDENTIALS.md). Never put passwords in commands, chat or Git.

## Verification

```powershell
.venv/Scripts/python -m pytest -q
node tests/pwa_worker.test.cjs
```

Python tests use disposable databases. Node is only a test tool for the dependency-free service-worker harness; the application itself remains Flask and vanilla JavaScript. Runtime dependency versions are pinned in requirements.txt. See [release preparation and evidence](docs/RELEASE.md), [release notes](RELEASE_NOTES.md), [specification](docs/MASTER_SPECIFICATION.md), [implementation checklist](docs/IMPLEMENTATION_CHECKLIST.md) and [progress tracker](docs/PROGRESS.md).

## Install as an app

Open TrekNow in compatible Chrome or Edge and choose the address-bar Install TrekNow icon or browser installation menu. On compatible mobile browsers use Install app or Add to Home Screen. Native prompts vary by browser and engagement. HTTPS is required outside localhost/loopback; a phone visiting a plain HTTP LAN address is not an installability test.

The app opens in a standalone window with branded icons. Only a generic offline screen and application icons are cached. Authentication pages, CSRF tokens, customer records and staff/admin pages are never stored by the service worker. Dynamic pages use no-store. Authentication, bookings, payment recording and database operations require a server connection. Writes are not queued. Reconnect and check the existing record before retrying a failed submission.

## Photographs and scope

Destination photographs are stored locally with visible attribution. [Photo metadata](static/destinations/sources.json) and [attribution notes](docs/PHOTO_ATTRIBUTION.md) record sources, licenses and transformations. Custom uploads take precedence; unknown destinations use a neutral fallback. The hero remains exclusive to the landing hero.

TrekNow intentionally excludes attendance, multiple guides per trek, partial reservation changes, advanced reporting, email recovery and real payment processing. It preserves the small Flask stack and clear role permissions.

Live demo: https://treknow.onrender.com

Repository: https://github.com/DC-Hub753/Trekking-Management-Application

The global demonstration banner was removed from the site at the owner’s request. The temporary-hosting and simulated-payment limitations described above still apply.
