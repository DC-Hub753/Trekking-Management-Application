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

Passwords for new customers and staff require at least 8 characters. The local login and registration throttle allows 15 submissions per source IP per minute per process. Before deployment, review proxy behavior, secret management, backups and durable storage. No production migration is authorized.
