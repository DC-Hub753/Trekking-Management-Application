from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from models import Booking, Participant, Staff, Trek, User, db
from test_foundation import add_trek, post, register_user

GROUP = dict(count="3", guest_name=["Devi Rai", "Nitin Kumar"], age=["27", "30", "14"])


def test_group_booking_and_cancellation(app, client):
    tid = add_trek(app, slots=5)
    register_user(client)
    with app.app_context():
        trek = db.session.get(Trek, tid)
        trek.price = 249
        staff = Staff(name="Guide", email="guide@example.test", password="unused", approved=True)
        db.session.add(staff)
        db.session.flush()
        trek.staff_id = staff.id
        db.session.commit()

    path = f"/user/book/{tid}"
    for invalid in [dict(count="0"), dict(count="6"), dict(guest_name=["Devi"]),
                    dict(guest_name=["  ", "Guest"]), dict(age=["0","20","35"]),
                    dict(age=["35","abc","12"]), dict(age=["35","15","121"]), dict(age=[])]:
        post(client, path, **{**GROUP, **invalid})
    with app.app_context():
        assert Booking.query.count() == 0 and db.session.get(Trek, tid).slots == 5
    post(client, path, **GROUP, total="1", holder="Fake")
    page = client.get("/user/history").get_data(as_text=True)
    assert "Confirmed for 3 participants" in page and "₹747" in page
    post(client, path, count="1", age="30")
    with app.app_context():
        booking = Booking.query.one()
        bid = booking.id
        assert [(p.name,p.age) for p in booking.participants] == [
            ("Test User",27), ("Devi Rai",30), ("Nitin Kumar",14)]
        assert booking.trek.slots == 2 and booking.total == 747
        booking.trek.price = 599
        db.session.commit()

    for role, url in [("staff", f"/staff/participants/{tid}"), ("admin", "/admin/bookings")]:
        viewer = app.test_client()
        with viewer.session_transaction() as session:
            session["_user_id"] = role + "-1"
        assert viewer.get(url).status_code == 200
        page = viewer.get(f"/bookings/{bid}").get_data(as_text=True)
        assert all(s in page for s in ("Devi Rai", "Age 14", "₹747", "Unpaid", "3 participants"))
    assert b"Devi Rai" not in app.test_client().get(f"/treks/{tid}").data
    for _ in range(2):
        post(client, f"/user/cancel/{bid}")
    with app.app_context():
        assert db.session.get(Trek, tid).slots == 5
        assert Booking.query.one().status == "Cancelled" and Participant.query.count() == 3
    post(client, path, **GROUP)
    with app.app_context():
        assert Booking.query.filter_by(status="Booked").one().total == 1797
        assert db.session.get(Trek, tid).slots == 2


@pytest.mark.parametrize("people,places", [([1,2],5), ([1,1],8)])
def test_simultaneous_groups(app, people, places):
    tid = add_trek(app, slots=places)
    gate = Barrier(2)
    with app.app_context():
        db.session.add_all([User(name="Tester", email=f"{i}@example.test", password="unused") for i in [1,2]])
        db.session.commit()

    def reserve(uid):
        client = app.test_client()
        with client.session_transaction() as session:
            session["_user_id"] = f"user-{uid}"
        gate.wait(timeout=15)
        return post(client, f"/user/book/{tid}", **GROUP).location

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(reserve, people))
    assert sorted(results) == ["/user/history", "/user/treks"]
    with app.app_context():
        assert Booking.query.count() == 1 and Participant.query.count() == 3
        assert db.session.get(Trek, tid).slots == places - 3
