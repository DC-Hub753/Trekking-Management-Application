import pytest
from app_factory import create_app
from models import db


@pytest.fixture
def app(tmp_path):
    app = create_app({
        'TESTING': True,
        'PRODUCTION': False,
        'SECRET_KEY': 'test-only-key',
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + str(tmp_path / 'test.db'),
        'ADMIN_USERNAME': 'test-admin',
        'ADMIN_PASSWORD': 'local-test-password',
        'SESSION_COOKIE_SECURE': False,
        'REMEMBER_COOKIE_SECURE': False,
    })
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()
