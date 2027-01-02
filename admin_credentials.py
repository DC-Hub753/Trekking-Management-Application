"""Explicit administrator credential updates without logging or storing plaintext."""
import json
import os
from pathlib import Path

import click
from flask import current_app
from sqlalchemy import update
from werkzeug.security import check_password_hash

from models import Admin, Staff, User, db
from routes.auth import hash_new


def update_administrator(username, password, revision=None):
    """Update the existing administrator in place, or initialize an empty install."""
    username = (username or "").strip()
    if not 1 <= len(username) <= 50 or any(c.isspace() for c in username):
        raise ValueError("Use a username of 1–50 characters without whitespace.")
    for model in (User, Staff):
        if model.query.filter(db.func.lower(model.email) == username.lower()).first():
            raise ValueError("That login identifier belongs to another account.")
    # A write first serializes count/bootstrap across SQLite processes.
    db.session.execute(update(Admin).values(singleton=Admin.singleton))
    admins = Admin.query.all()
    if len(admins) > 1:
        raise ValueError("Multiple administrators found. No accounts were changed.")
    password_hash = hash_new(password)
    admin = admins[0] if admins else Admin(singleton=1)
    admin.username = username
    if revision is not None:
        admin.credential_revision = revision
    if not admin.password or not check_password_hash(admin.password, password):
        admin.password = password_hash
    db.session.add(admin)
    db.session.commit()
    return admin.id


def synchronize_configured_revision(app):
    """Apply an intentional Render credential rotation once, including on free services."""
    revision = app.config.get("ADMIN_CREDENTIALS_REVISION")
    if not app.config.get("PRODUCTION") or not revision:
        return
    revision = revision.strip()
    if not revision or len(revision) > 80:
        raise ValueError("ADMIN_CREDENTIALS_REVISION must contain 1–80 characters.")
    admin = Admin.query.one_or_none()
    if admin and admin.credential_revision == revision:
        return
    username = app.config.get("ADMIN_USERNAME")
    password = app.config.get("ADMIN_PASSWORD")
    if not username or not password:
        raise ValueError("Set both ADMIN_USERNAME and ADMIN_PASSWORD for the new credential revision.")
    update_administrator(username, password, revision=revision)


def register(app):
    @app.cli.command("configure-admin")
    @click.option("--from-env", is_flag=True, help="Read ADMIN_USERNAME and ADMIN_PASSWORD from the process environment.")
    @click.option("--demo", is_flag=True, help="Save only a private local demo override, without changing any database.")
    def configure_admin(from_env, demo):
        """Enter credentials privately, or explicitly apply configured environment values."""
        if demo and from_env:
            raise click.ClickException("Use either private demo entry or environment synchronization.")
        if from_env:
            username = current_app.config.get("ADMIN_USERNAME")
            password = current_app.config.get("ADMIN_PASSWORD")
            if not username or not password:
                raise click.ClickException("Set both ADMIN_USERNAME and ADMIN_PASSWORD before syncing.")
        else:
            username = click.prompt("Preferred admin username", hide_input=True)
            password = click.prompt("Preferred admin password", hide_input=True, confirmation_prompt=True)
            prompt = "Save a private override for the isolated local demo?" if demo else "Update the existing administrator in this configured database?"
            if not click.confirm(prompt):
                raise click.Abort()
        try:
            if demo:
                username = username.strip()
                if not 1 <= len(username) <= 50 or any(c.isspace() for c in username):
                    raise ValueError("Use a username of 1–50 characters without whitespace.")
                payload = {"username": username, "password_hash": hash_new(password)}
                path = Path(current_app.instance_path) / "demo-admin.json"
                temporary = path.with_suffix(".json.tmp")
                with temporary.open("w", encoding="utf8") as handle:
                    json.dump(payload, handle)
                os.replace(temporary, path)
                click.echo("Private demo override saved. Restart the isolated preview to apply it. No database or production setting was changed.")
                return
            admin_id = update_administrator(username, password, revision=current_app.config.get("ADMIN_CREDENTIALS_REVISION") if from_env else None)
        except ValueError as error:
            db.session.rollback()
            raise click.ClickException(str(error)) from None
        click.echo(f"Administrator updated in place (account ID {admin_id}). Credentials were not printed or saved to files.")
