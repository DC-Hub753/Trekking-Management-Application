from datetime import date, timedelta
import re

import pytest

from app_factory import create_app
from models import Admin, Booking, Staff, Trek, User, db


def csrf(client, page='/login'):
    response = client.get(page)
    assert response.status_code == 200
    match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
    assert match is not None, page
    return match.group(1).decode()


def post(client, path, page='/login', **data):
    return client.post(path, data={'csrf_token': csrf(client, page), **data})


def login(client, identity='test-admin', password='local-test-password'):
    return post(client, '/login', email=identity, password=password)


def add_trek(app, slots=2, assigned=None):
    with app.app_context():
        trek = Trek(name='Test trail', location='Test location', difficulty='Easy', duration=1,
                    slots=slots, status='Open', start_date=date.today()+timedelta(days=3),
                    end_date=date.today()+timedelta(days=3), staff_id=assigned)
        db.session.add(trek)
        db.session.commit()
        return trek.id


@pytest.mark.parametrize('path', ['/', '/login', '/register-user', '/register-staff'])
def test_public_pages(client, path):
    assert client.get(path).status_code == 200


@pytest.mark.parametrize('path', ['/admin/dashboard', '/staff/dashboard', '/user/dashboard'])
def test_login_required(client, path):
    assert client.get(path).status_code == 302


@pytest.mark.parametrize('path', ['/logout', '/admin/delete-trek/1', '/admin/approve-staff/1',
                                  '/admin/blacklist-staff/1', '/admin/blacklist-user/1',
                                  '/user/book/1', '/user/cancel/1'])
def test_mutations_post_only(client, path):
    assert client.get(path).status_code == 405
    assert client.post(path).status_code == 400


def test_admin_login_and_pages(client):
    assert login(client).location.endswith('/admin/dashboard')
    for path in ['/admin/dashboard', '/admin/add-trek', '/admin/treks', '/admin/staff', '/admin/users', '/admin/bookings']:
        assert client.get(path).status_code == 200
    assert post(client, '/logout', '/admin/dashboard').status_code == 302
    assert client.get('/admin/dashboard').status_code == 302


def register_user(client):
    response = post(client, '/register-user', '/register-user', name='Test User', email='user@example.test',
                    phone='0000000000', password='test-user-password')
    assert response.location.endswith('/login')
    assert login(client, 'user@example.test', 'test-user-password').location.endswith('/user/dashboard')


def test_booking_cancellation_preserves_existing_flow(app, client):
    trek_id = add_trek(app)
    register_user(client)
    assert client.get('/user/dashboard').status_code == 200
    assert client.get('/user/profile').status_code == 200
    assert post(client, f'/user/book/{trek_id}', '/user/treks', count="1", age="30").status_code == 302
    with app.app_context():
        booking = Booking.query.one()
        assert booking.status == 'Booked'
        assert db.session.get(Trek, trek_id).slots == 1
        booking_id = booking.id
    assert post(client, f'/user/cancel/{booking_id}', '/user/history').status_code == 302
    with app.app_context():
        assert db.session.get(Booking, booking_id).status == 'Cancelled'
        assert db.session.get(Trek, trek_id).slots == 2
    assert post(client, f'/user/cancel/{booking_id}', '/user/history').status_code == 302
    with app.app_context():
        assert db.session.get(Trek, trek_id).slots == 2


def test_staff_registration_approval_and_assignment(app, client):
    trek_id = add_trek(app)
    assert post(client, '/register-staff', '/register-staff', name='Test Staff', email='staff@example.test',
                phone='0000000000', base_location='Pune', experience='Three years', password='test-staff-password').status_code == 302
    assert login(client).status_code == 302
    with app.app_context():
        staff_id = Staff.query.one().id
    assert post(client, f'/admin/approve-staff/{staff_id}', '/admin/staff').status_code == 302
    assert post(client, f'/admin/assign-staff/{staff_id}', f'/admin/assign-staff/{staff_id}', trek_id=trek_id).status_code == 302
    post(client, '/logout', '/admin/dashboard')
    assert login(client, 'staff@example.test', 'test-staff-password').location.endswith('/staff/dashboard')
    for path in ['/staff/dashboard', '/staff/treks', '/staff/profile', f'/staff/participants/{trek_id}', f'/staff/update/{trek_id}']:
        assert client.get(path).status_code == 200
    assert client.get('/admin/dashboard').status_code == 302


def test_blacklisted_active_session_is_revoked(app, client):
    register_user(client)
    with app.app_context():
        user = User.query.one()
        user.is_blacklisted = True
        db.session.commit()
    response = client.get('/user/dashboard')
    assert response.location.endswith('/login')
    with client.session_transaction() as session:
        assert '_user_id' not in session


def test_admin_delete_requires_confirmation_and_preserves_history(app, client):
    reserved_id, draft_id = add_trek(app), add_trek(app)
    register_user(client)
    post(client, f'/user/book/{reserved_id}', '/user/treks', count="1", age="30")
    post(client, '/logout', '/user/dashboard')
    login(client)
    post(client, f'/admin/delete-trek/{reserved_id}', '/admin/treks', confirmation='DELETE')
    post(client, f'/admin/delete-trek/{draft_id}', '/admin/treks', confirmation='wrong')
    with app.app_context():
        assert db.session.get(Trek, reserved_id) is not None
        assert db.session.get(Trek, draft_id) is not None
    post(client, f'/admin/delete-trek/{draft_id}', '/admin/treks', confirmation='DELETE')
    with app.app_context():
        assert db.session.get(Trek, draft_id) is None
        assert Booking.query.count() == 1


def test_production_missing_key_fails_before_database_init():
    with pytest.raises(RuntimeError, match='SECRET_KEY'):
        create_app({'PRODUCTION': True, 'SECRET_KEY': None, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})


def test_local_missing_key_supports_sessions():
    app = create_app({'PRODUCTION': False, 'SECRET_KEY': None, 'ADMIN_USERNAME': None,
                      'ADMIN_PASSWORD': None, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    assert app.secret_key
    client = app.test_client()
    response = post(client, '/login', email='unknown', password='wrong')
    assert response.status_code == 200


def test_existing_admin_is_not_duplicated(tmp_path):
    config = {'PRODUCTION': False, 'SECRET_KEY':'test', 'SQLALCHEMY_DATABASE_URI':'sqlite:///'+str(tmp_path/'existing.db'),
              'ADMIN_USERNAME':'first', 'ADMIN_PASSWORD':'original-test-password'}
    first = create_app(config)
    second = create_app({**config, 'ADMIN_USERNAME':'second'})
    with second.app_context():
        assert Admin.query.count() == 1
        assert Admin.query.one().username == 'first'


def test_rebooking_after_cancellation(app, client):
    trek_id = add_trek(app)
    register_user(client)
    post(client, f'/user/book/{trek_id}', '/user/treks', count="1", age="30")
    # A duplicate active booking is not allowed.
    post(client, f'/user/book/{trek_id}', '/user/treks', count="1", age="30")
    with app.app_context():
        booking = Booking.query.one()
        booking_id = booking.id
        assert db.session.get(Trek, trek_id).slots == 1
    post(client, f'/user/cancel/{booking_id}', '/user/history')
    post(client, f'/user/book/{trek_id}', '/user/treks', count="1", age="30")
    with app.app_context():
        assert Booking.query.filter_by(status='Booked').count() == 1
        assert Booking.query.filter_by(status='Cancelled').count() == 1
        assert db.session.get(Trek, trek_id).slots == 1
