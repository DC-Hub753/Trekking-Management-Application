# Development setup — foundation workstream

This checkpoint is NOT the final TrekNow release. It preserves the existing app and SQLite tables. It can run as `python app.py` or `gunicorn app:app` as before. Do not replace the production service or merge main yet.

- Install `python -m pip install -r requirements-dev.txt` in a virtual environment.
- Optional: copy `.env.example` to `.env`; populate SECRET_KEY with a generated unique private value, and provide ADMIN_USERNAME and ADMIN_PASSWORD if initializing a fresh DB. A temporary session key is generated in development if unset, so sessions expire on restart. Existing admin account is preserved. Never commit actual values. Production requires SECRET_KEY and uses secure cookies.
- Run `python app.py` and visit local port 5000; run `python -m pytest -q` for isolated regression tests.
- Existing local `instance/trekking.db` is retained; no schema migration in this patch. Back it up before later migrations. A source snapshot is not a database backup.
