from test_foundation import add_trek, login, post, register_user
from models import Booking, Staff, Trek, db


def test_payment_scope_and_snapshot(app, client):
    tid = add_trek(app)
    with app.app_context():
        db.session.get(Trek, tid).price = 800
        db.session.add_all([Staff(name="Guide", email=f"{i}@test.local", password="unused", approved=True)
                            for i in (1, 2)])
        db.session.commit()
    register_user(client)
    post(client, f"/user/book/{tid}", count="1", age="30")
    path = "/bookings/1/payment"
    assert post(client, path, payment="Paid").status_code == 403
    with app.app_context():
        trek = db.session.get(Trek, tid)
        trek.price, trek.staff_id = 1200, 1
        db.session.commit()
        assert Booking.query.one().price == 800
    with client.session_transaction() as session:
        session["_user_id"] = "staff-2"
    assert post(client, path, payment="Paid").status_code == 403
    assert client.get(f"/staff/participants/{tid}").status_code == 302
    with client.session_transaction() as session:
        session["_user_id"] = "staff-1"
    assert post(client, path, payment="Paid").status_code == 302
    assert post(client, path, payment="Refunded").status_code == 403
    assert b"Test User" in client.get(f"/staff/participants/{tid}").data
    login(client)
    assert post(client, path, payment="Refunded",reason="Offline refund completed").status_code == 302
    with app.app_context():
        assert Booking.query.one().payment == "Refunded"


def test_trek_validation_and_assignment(app, client):
    login(client)
    form = dict(name="Hill", location="Town", start_date="2038-01-01", end_date="2038-01-02",
                difficulty="Easy", price="100", slots="4")
    for field, bad in [("slots", "-1"), ("price", "abc"), ("end_date", "2037-01-01")]:
        assert post(client, "/admin/add-trek", **{**form, field: bad}).status_code == 200
    assert post(client, "/admin/add-trek", **form).status_code == 302
    assert client.get("/admin/edit-trek/1").status_code == 200
    post(client, "/admin/edit-trek/1", **form, original_slots="3", status="Closed")
    with app.app_context():
        trek = Trek.query.one()
        assert trek.duration == 2 and trek.status == "Open"
        db.session.add(Staff(name="Pending", email="pending@example.test", password="unused"))
        db.session.commit()
    assert post(client, "/admin/assign-staff/1", trek_id="1").status_code == 403
    post(client, "/admin/approve-staff/1")
    assert post(client, "/admin/assign-staff/1", trek_id="999").status_code == 400


def test_pending_and_duplicate_registration(client):
    data = dict(name="Applicant", email="test@example.test", password="strong-passphrase", phone="9876543210",base_location="Pune",experience="Three years of hill walking")
    post(client, "/register-staff", **data)
    assert b"already registered" in post(client, "/register-user", **{**data, "email":"TEST@example.test"}).data
    assert login(client, data["email"], data["password"]).location.endswith("/login")
    assert client.get("/staff/dashboard").status_code == 302



def test_account_throttle(client):
    for _ in range(15):
        assert login(client, "unknown", "invalid").status_code == 200
    assert login(client, "unknown", "invalid").status_code == 429
    assert client.get("/treks").status_code == 200


def test_account_lists_and_access_restore(client):
    register_user(client)
    post(client, "/logout")
    post(client, "/register-staff", name="Guide", email="guide@example.test", phone="9876543210",base_location="Pune",experience="Three years", password="staff-passphrase")
    login(client)
    assert b"Approve" in client.get("/admin/account/staff/1").data
    assert b"Test User" in client.get("/admin/account/user/1").data
    post(client, "/admin/blacklist-user/1")
    assert b"Restore access" in client.get("/admin/account/user/1").data
    post(client, "/admin/blacklist-user/1", restore="1")
    assert b"Block access" in client.get("/admin/account/user/1").data


def test_password_boundary(client):
    for role in ("staff", "user"):
        path = "/register-" + role
        data = dict(name="Tester", email=role+"@example.test", phone="9876543210",base_location="Pune",experience="Three years of hill walking")
        assert b'minlength="8"' in client.get(path).data
        for weak in ("Trail77", "aaaaaaaa", "password"):
            assert post(client, path, password=weak, **data).status_code == 200
        assert post(client, path, password="Trail77!", **data).status_code == 302
    assert login(client, "user@example.test", "Trail77!").location.endswith("/user/dashboard")
    assert post(client, "/password", current_password="Trail77!", password="Hike123").status_code == 200
    assert post(client, "/password", current_password="Trail77!", password="Hike123!").status_code == 302
    assert login(client, "user@example.test", "Hike123!").location.endswith("/user/dashboard")
