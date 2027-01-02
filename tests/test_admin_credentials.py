from secrets import token_urlsafe

import pytest
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash
from flask_migrate import upgrade
from sqlalchemy import text

from admin_credentials import update_administrator
from app_factory import create_app
from models import db, Admin, User


def test_env_sync_preserves_account_and_does_not_print_secrets(app):
    username = "preferred-" + token_urlsafe(8)
    password = token_urlsafe(24)
    with app.app_context():
        original = Admin.query.one()
        original_id = original.id
    app.config.update(ADMIN_USERNAME=username, ADMIN_PASSWORD=password)
    result = app.test_cli_runner().invoke(args=["configure-admin", "--from-env"])
    assert result.exit_code == 0
    assert username not in result.output and password not in result.output
    with app.app_context():
        admin = Admin.query.one()
        assert admin.id == original_id and admin.username == username
        assert admin.password != password and check_password_hash(admin.password, password)
        original_hash = admin.password
    result = app.test_cli_runner().invoke(args=["configure-admin", "--from-env"])
    with app.app_context():
        assert Admin.query.count() == 1 and Admin.query.one().password == original_hash


def test_private_prompts(app):
    username = "private-" + token_urlsafe(6)
    password = token_urlsafe(24)
    result = app.test_cli_runner().invoke(args=["configure-admin"],
        input="\n".join([username, password, password, "y", ""]))
    assert result.exit_code == 0, result.output
    assert username not in result.output and password not in result.output
    with app.app_context(): assert Admin.query.one().username == username


def test_invalid_input_preserves_admin(app):
    with app.app_context():
        admin = Admin.query.one()
        before = (admin.id, admin.username, admin.password)
        with pytest.raises(ValueError):
            update_administrator("new", "short")
        db.session.rollback()
        assert (admin.id, admin.username, admin.password) == before
        db.session.add(User(name="Existing", email="used@example.test", password="test-only"))
        db.session.commit()
        with pytest.raises(ValueError):
            update_administrator("USED@example.test", token_urlsafe(24))
        db.session.rollback()
        assert (admin.id, admin.username, admin.password) == before


def test_database_rejects_second_admin_and_alternate_singleton(app):
    with app.app_context():
        for singleton in (1, 2):
            with pytest.raises(IntegrityError):
                db.session.add(Admin(username=token_urlsafe(10), password=token_urlsafe(24), singleton=singleton))
                db.session.commit()
            db.session.rollback()
        assert Admin.query.count() == 1


def test_missing_environment_pair_is_safe(app):
    app.config["ADMIN_PASSWORD"] = None
    result = app.test_cli_runner().invoke(args=["configure-admin", "--from-env"])
    assert result.exit_code != 0
    with app.app_context(): assert Admin.query.count() == 1


def test_migration_refuses_multiple_existing_admins_without_removal():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"}, initialize=False)
    with app.app_context():
        upgrade(revision="0005")
        db.session.execute(text("INSERT INTO admins (id,username,password) VALUES (4,'one','hash'),(5,'two','hash')"))
        db.session.commit()
        with pytest.raises(SystemExit):
            upgrade()
        assert db.session.execute(text("SELECT id FROM admins ORDER BY id")).scalars().all() == [4, 5]


def test_demo_override_contains_only_hash_and_isolated_from_database(app,tmp_path):
    import json
    app.instance_path=str(tmp_path)
    username="demo-"+token_urlsafe(6)
    password=token_urlsafe(24)
    with app.app_context():before=Admin.query.one().username
    result=app.test_cli_runner().invoke(args=["configure-admin","--demo"],
        input="\n".join([username,password,password,"y",""]))
    assert result.exit_code==0,result.output
    assert password not in result.output and username not in result.output
    payload=json.loads((tmp_path/"demo-admin.json").read_text())
    assert payload["username"]==username
    assert password not in (tmp_path/"demo-admin.json").read_text()
    assert check_password_hash(payload["password_hash"],password)
    with app.app_context():assert Admin.query.one().username==before


def test_production_revision_updates_once_and_preserves_manual_changes(app):
    from admin_credentials import synchronize_configured_revision
    first_password=token_urlsafe(24)
    app.config.update(PRODUCTION=True, ADMIN_USERNAME="chosen-"+token_urlsafe(6),
                      ADMIN_PASSWORD=first_password, ADMIN_CREDENTIALS_REVISION="1")
    with app.app_context():
        original_id=Admin.query.one().id
        synchronize_configured_revision(app)
        admin=Admin.query.one()
        assert admin.id==original_id and admin.credential_revision=="1"
        assert check_password_hash(admin.password,first_password)
        manual_password=token_urlsafe(24)
        update_administrator(admin.username,manual_password)
        synchronize_configured_revision(app)
        assert check_password_hash(Admin.query.one().password,manual_password)
        app.config.update(ADMIN_PASSWORD=token_urlsafe(24),ADMIN_CREDENTIALS_REVISION="2")
        synchronize_configured_revision(app)
        assert Admin.query.one().id==original_id and Admin.query.one().credential_revision=="2"
        assert check_password_hash(Admin.query.one().password,app.config["ADMIN_PASSWORD"])


def test_local_environment_revision_does_not_rotate_account(app):
    from admin_credentials import synchronize_configured_revision
    app.config.update(PRODUCTION=False,ADMIN_CREDENTIALS_REVISION="1",ADMIN_PASSWORD=token_urlsafe(24))
    with app.app_context():
        before=Admin.query.one().password
        synchronize_configured_revision(app)
        assert Admin.query.one().password==before
