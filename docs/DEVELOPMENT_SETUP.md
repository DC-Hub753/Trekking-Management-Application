# TrekNow local development

Use a virtual environment and install `python -m pip install -r requirements-dev.txt`. Run `python -m pytest -q` for disposable SQLite tests. Use `python demo.py` for the in-memory public and customer preview on port 5088. No administrator is seeded in the preview.

## Persistent local installation

Use a private .env based on .env.example. Set TREKNOW_DB_PATH to an absolute path under instance/ with forward slashes. The default remains instance/trekking.db. Set a unique SECRET_KEY or development sessions expire on restart. For a new installation only, configure ADMIN_USERNAME and ADMIN_PASSWORD together. Existing administrator credentials are retained. Keep credentials, databases and backups out of Git.

Normal startup with `python app.py` initializes a blank database and serves port 5000. Apply migrations explicitly to existing databases before startup. For a demo of all roles, use a separate blank database, configure an administrator, register staff and a customer, then approve staff, add a future trek and assign it. Sign in as the customer to book and as the assigned staff member to record payment.

## Rehearse migrations

Stop writers and verify a separate SQLite backup. Point TREKNOW_DB_PATH to a private working copy and run the following commands from the repository root.

```sh
python -m flask --app app_factory:migration_app db upgrade
python -m flask --app app_factory:migration_app db current
```

The CLI skips administrator bootstrap. Revision 0001 checks the legacy schema. Revision 0002 adds wishlist, description, price and offline payment fields. Revision 0003 creates a participant for each existing booking with its account name and an unknown age. Unknown historical amounts and payments remain unset. Compare original records and run SQLite integrity checks before using a migrated copy. Investigate mismatches rather than forcing a stamp. Restore the verified backup for rollback with matching source.

Passwords for new customers and staff require at least 8 characters. The local login and registration throttle allows 15 submissions per source IP per minute per process. The approved free portfolio release uses one Gunicorn worker with four threads. The throttle is intentionally process-local and may group traffic behind the hosting proxy; it is not a distributed commercial rate limiter.

## Approved free portfolio deployment

See [RELEASE.md](RELEASE.md) and render.yaml. Set APP_ENV=production and PORTFOLIO_MODE=true only for the public portfolio. SECRET_KEY must be a private stable random value. ADMIN_USERNAME and ADMIN_PASSWORD must be set together through Render Environment, with ADMIN_CREDENTIALS_REVISION=1. No plaintext credential belongs in this repository. Prefer the existing hidden-input command for local configuration.

Render starts by running migrations, then Gunicorn on 0.0.0.0 and the platform's PORT. A blank database is safely migrated to 0007. The configured single admin and seven sample treks are recreated when needed. This does not seed customer or staff accounts. Restarting an existing database does not replace its records or duplicate its admin. Increment ADMIN_CREDENTIALS_REVISION to intentionally apply a later credential change to an existing admin.

Render Free SQLite and runtime cover files are temporary and may reset on inactivity, restart or redeployment. Bundled destination photographs are retained. The user explicitly accepted this for a portfolio demonstration, not commercial bookings. No paid disk, external database or payment gateway is configured. Keep real records in local private backups. No local database is uploaded during deployment.

The 0004 payment fields preserve unknown historical amounts; 0005 adds private trek review and assignment history; 0006 enforces one admin; 0007 tracks explicit admin credential rotation. Rehearse all migrations against a copy before upgrading a database you intend to retain. Use SQLite's backup API with writers stopped, run integrity_check and foreign_key_check, compare original columns/IDs, and preserve the backup with the corresponding Git revision. Do not overwrite the original to rehearse. Restoring a backup also requires compatible application code.
