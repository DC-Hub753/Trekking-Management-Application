"""Application setup shared by development, production and isolated tests."""
import os
import secrets
from time import monotonic
from threading import Lock
from pathlib import Path

from flask_migrate import Migrate, upgrade
from dotenv import load_dotenv
from flask import abort, Flask, redirect, render_template, request, url_for, flash
from flask_login import current_user, logout_user
from flask_wtf.csrf import CSRFError, CSRFProtect

from config import DB_PATH, login_manager
from models import Admin, Staff, Trek, User, db
from routes.admin import register_admin_routes
from routes.auth import COMMON_PASSWORDS, hash_new, register_auth_routes
from routes.staff import register_staff_routes
from routes.user import register_user_routes, available, today


csrf = CSRFProtect()
ROOT = Path(__file__).resolve().parent


def create_app(test_config=None, *, initialize=True):
    load_dotenv(ROOT / '.env', override=False)
    production = os.environ.get('APP_ENV', '').lower() == 'production' or os.environ.get('RENDER', '').lower() == 'true'
    app = Flask(__name__, template_folder=str(ROOT / 'templates'), static_folder=str(ROOT / 'static'))
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY'),
        SQLALCHEMY_DATABASE_URI='sqlite:///' + os.getenv('TREKNOW_DB_PATH', DB_PATH),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MAX_CONTENT_LENGTH=6 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=production,
        REMEMBER_COOKIE_HTTPONLY=True,
        REMEMBER_COOKIE_SAMESITE='Lax',
        REMEMBER_COOKIE_SECURE=production,
        ADMIN_USERNAME=os.environ.get('ADMIN_USERNAME'),
        ADMIN_PASSWORD=os.environ.get('ADMIN_PASSWORD'),
        ADMIN_CREDENTIALS_REVISION=os.environ.get('ADMIN_CREDENTIALS_REVISION'),
        PRODUCTION=production,
        PORTFOLIO_MODE=os.environ.get('PORTFOLIO_MODE', '').lower() == 'true',
    )
    if test_config:
        app.config.update(test_config)
    if not app.config['SECRET_KEY']:
        if app.config['PRODUCTION']:
            raise RuntimeError('SECRET_KEY must be configured in production.')
        app.config['SECRET_KEY'] = secrets.token_hex(32)
        app.logger.warning('Using a temporary local session key. Set SECRET_KEY in .env to retain sessions between restarts.')

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    Migrate(app, db, directory=str(ROOT / "migrations"))
    login_manager.init_app(app)
    csrf.init_app(app)
    app.jinja_env.filters["datefmt"] = lambda value: value.strftime("%d %b %Y") if value else "Unscheduled"
    app.jinja_env.filters["zip_treks"] = lambda ids,treks: [(t.id,t.name) for t in treks]
    from admin_credentials import register as register_admin_credentials
    register_admin_credentials(app)

    from routes.pwa import register as register_pwa
    register_pwa(app)

    if initialize:
        with app.app_context():
            initialize_database(app)

    @app.route('/')
    def home():
        return render_template('index.html', treks=available().limit(3).all())

    @app.context_processor
    def navigation():
        from routes.photos import photo
        role = current_user.get_id().split('-')[0] if current_user.is_authenticated else None
        return dict(role=role, today=today(), common_passwords=COMMON_PASSWORDS, destination_photo=photo)

    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        if request.endpoint not in {"static", "pwa_manifest", "pwa_worker", "pwa_offline"}:
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(429)
    @app.errorhandler(500)
    def error_page(error):
        return render_template("errors/status.html", code=error.code), error.code

    # Small per-process throttle for the single-server portfolio app.
    attempts = {}
    lock = Lock()

    @app.before_request
    def throttle_accounts():
        if request.method != "POST" or request.endpoint not in {"login", "register_user", "register_staff"}:
            return
        now = monotonic()
        with lock:
            for ip in list(attempts):
                if attempts[ip][0] <= now:
                    del attempts[ip]
            ip = request.remote_addr
            deadline, count = attempts.get(ip, (now + 60, 0))
            if count >= 15:
                abort(429)
            attempts[ip] = (deadline, count + 1)

    @app.before_request
    def enforce_account_status():
        if request.endpoint in {"static", "pwa_manifest", "pwa_worker", "pwa_offline"}:
            return None
        # Check current database state on every authenticated request, not just login.
        if isinstance(current_user._get_current_object(), User) and current_user.is_blacklisted:
            logout_user()
            flash('Your account is unavailable. Please contact TrekNow support.', 'warning')
            return redirect(url_for('login'))
        if isinstance(current_user._get_current_object(), Staff) and (current_user.blacklisted or not current_user.approved):
            logout_user()
            flash('Your staff access is unavailable. Please contact the administrator.', 'warning')
            return redirect(url_for('login'))

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return render_template('errors/csrf.html'), 400

    register_auth_routes(app)
    register_admin_routes(app)
    register_user_routes(app)
    register_staff_routes(app)
    from routes.images import cover_file
    app.add_url_rule('/covers/<name>','cover_file',cover_file)
    from routes.manage import register
    register(app)
    from routes.review import register as register_review
    register_review(app)
    return app


def migration_app():
    """Run the migration CLI without creating tables or seeding accounts."""
    return create_app(initialize=False)


def initialize_database(app):
    fresh_database = not db.inspect(db.engine).get_table_names()
    if fresh_database:
        upgrade()
    elif "approval" not in {c["name"] for c in db.inspect(db.engine).get_columns("treks")}:
        raise RuntimeError("Back up the legacy database and run flask --app app_factory:migration_app db upgrade.")
    elif "credential_revision" not in {c["name"] for c in db.inspect(db.engine).get_columns("admins")}:
        raise RuntimeError("Back up the database and run flask --app app_factory:migration_app db upgrade.")
    # Do not create another administrator on an existing installation.
    username = app.config['ADMIN_USERNAME']
    password = app.config['ADMIN_PASSWORD']
    if app.config['PRODUCTION'] and app.config['PORTFOLIO_MODE'] and not (username and password):
        raise RuntimeError('Portfolio deployment requires ADMIN_USERNAME and ADMIN_PASSWORD in the environment.')
    if Admin.query.count() > 1:
        raise RuntimeError("Only one administrator is permitted. No accounts were changed.")
    if not Admin.query.first():
        if bool(username) != bool(password):
            raise RuntimeError('Set both ADMIN_USERNAME and ADMIN_PASSWORD, or neither.')
        if username and password:
            from admin_credentials import update_administrator
            update_administrator(username, password)
    from admin_credentials import synchronize_configured_revision
    synchronize_configured_revision(app)
    if app.config['PORTFOLIO_MODE'] and not Trek.query.first():
        from portfolio import seed_public_treks
        seed_public_treks()
