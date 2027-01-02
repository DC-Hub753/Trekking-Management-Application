"""Local portfolio preview. All changes disappear when the process ends."""
from secrets import token_urlsafe

from app_factory import create_app
from portfolio import seed_public_treks


def demo_app():
    app = create_app(dict(SQLALCHEMY_DATABASE_URI="sqlite:///:memory:", PRODUCTION=False,
                          SECRET_KEY=token_urlsafe(32), ADMIN_USERNAME=None, ADMIN_PASSWORD=None,
                          SESSION_COOKIE_SECURE=False, REMEMBER_COOKIE_SECURE=False))
    with app.app_context():
        seed_public_treks()
    return app


if __name__ == "__main__":
    demo_app().run(host="127.0.0.1", port=5088, debug=False, threaded=False)
