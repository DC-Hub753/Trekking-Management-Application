from app_factory import create_app
from models import Admin, Trek, User, Staff, db
from werkzeug.security import check_password_hash
from flask_migrate import upgrade
import pytest


def portfolio_config(path):
    return dict(PRODUCTION=True, PORTFOLIO_MODE=True, SECRET_KEY='test-only-key',
                SQLALCHEMY_DATABASE_URI='sqlite:///' + str(path),
                ADMIN_USERNAME='release-test-admin', ADMIN_PASSWORD='release-test-password',
                ADMIN_CREDENTIALS_REVISION='1')


def test_portfolio_recreation_and_existing_records(tmp_path, monkeypatch):
    monkeypatch.setenv('APP_ENV', 'production')
    config = portfolio_config(tmp_path / 'portfolio.db')
    # Render runs migrations before Gunicorn starts; seeding still works afterwards.
    migrated = create_app(config, initialize=False)
    with migrated.app_context():
        upgrade()
    app = create_app(config)
    with app.app_context():
        assert Admin.query.count() == 1
        assert check_password_hash(Admin.query.one().password, config['ADMIN_PASSWORD'])
        assert Trek.query.count() == 7
        assert User.query.count() == Staff.query.count() == 0
        first = Trek.query.first()
        first.name = 'Preserved edited trek'
        db.session.commit()
        admin_id = Admin.query.one().id
    app = create_app(config)
    with app.app_context():
        assert Admin.query.one().id == admin_id
        assert Trek.query.count() == 7
        assert Trek.query.filter_by(name='Preserved edited trek').count() == 1
    # A separate fresh database gets the same configured administrator, not demo credentials.
    recreated = create_app({**config, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + str(tmp_path / 'recreated.db')})
    with recreated.app_context():
        assert Admin.query.count() == 1
        assert check_password_hash(Admin.query.one().password, config['ADMIN_PASSWORD'])
    client = recreated.test_client()
    response = client.get('/login', base_url='https://localhost')
    assert b'Portfolio demonstration' not in response.data
    assert b'portfolio-notice' not in response.data
    cookie = response.headers['Set-Cookie']
    assert 'Secure;' in cookie and 'HttpOnly;' in cookie and 'SameSite=Lax' in cookie
    assert response.headers['Cache-Control'] == 'no-store'
    assert response.headers['X-Content-Type-Options'] == 'nosniff'


def test_portfolio_requires_private_admin_configuration(tmp_path):
    with pytest.raises(RuntimeError, match='requires ADMIN_USERNAME'):
        create_app({**portfolio_config(tmp_path / 'missing.db'), 'ADMIN_PASSWORD': None})


def test_cover_upload_rejects_tiff_before_conversion(app, tmp_path):
    from io import BytesIO
    from PIL import Image
    from routes.images import save_cover
    data = BytesIO()
    Image.new('I', (1, 1)).save(data, 'TIFF')
    data.seek(0)
    app.instance_path = str(tmp_path)
    with app.test_request_context('/staff/create', method='POST',
                                  data={'cover': (data, 'disguised.png')}):
        with pytest.raises(ValueError, match='Invalid image'):
            save_cover()
    assert not (tmp_path / 'covers').exists()


@pytest.mark.parametrize('path', ['/', '/treks', '/login', '/register-user', '/register-staff'])
def test_public_pages_have_no_portfolio_banner(app, client, path):
    app.config['PORTFOLIO_MODE'] = True
    response = client.get(path)
    assert response.status_code == 200
    assert b'portfolio-notice' not in response.data
    assert b'Portfolio demonstration' not in response.data


def test_all_role_dashboards_have_no_portfolio_banner(app):
    app.config['PORTFOLIO_MODE'] = True
    with app.app_context():
        customer = User(name='Test customer', email='banner-user@example.test',
                        phone='0000000000', password='unused')
        staff = Staff(name='Test staff', email='banner-staff@example.test',
                      phone='0000000000', password='unused', approved=True)
        db.session.add_all([customer, staff])
        db.session.commit()
        identities = {
            'admin': Admin.query.one().get_id(),
            'user': customer.get_id(),
            'staff': staff.get_id(),
        }
    for role, identity in identities.items():
        client = app.test_client()
        with client.session_transaction() as session:
            session['_user_id'] = identity
        response = client.get(f'/{role}/dashboard')
        assert response.status_code == 200
        assert b'portfolio-notice' not in response.data
        assert b'Portfolio demonstration' not in response.data
