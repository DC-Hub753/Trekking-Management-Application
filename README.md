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
