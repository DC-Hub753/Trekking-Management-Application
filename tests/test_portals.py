from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from test_foundation import add_trek, login, post, register_user
from models import Booking, Trek, User, Wishlist, db


def test_discovery_and_wishlist(app, client):
    tid = add_trek(app)
    assert b"Test trail" in client.get("/treks?search=location&difficulty=Easy").data
    assert b"Test trail" not in client.get("/treks?difficulty=Hard").data
    assert b"Sign in to book" in client.get(f"/treks/{tid}").data
    register_user(client)
    for _ in range(2):
        post(client, f"/user/wishlist/{tid}")
    assert b"Test trail" in client.get("/user/wishlist").data
    with app.app_context():
        assert Wishlist.query.count() == 1
    post(client, "/logout")
    assert client.get("/user/wishlist").status_code == 302
    login(client)
    post(client, f"/user/wishlist/{tid}", remove="1")
    with app.app_context():
        assert Wishlist.query.count() == 1


def test_profile_and_password(app, client):
    register_user(client)
    post(client, "/user/profile", name="New", email="new@example.test", phone="")
    with app.app_context():
        assert User.query.one().email == "user@example.test"
    post(client, "/password", current_password="test-user-password", password="updated-secret-phrase")
    assert login(client, "user@example.test", "updated-secret-phrase").location.endswith("/user/dashboard")


def test_last_place(app):
    tid = add_trek(app, slots=1)
    gate = Barrier(2)
    with app.app_context():
        db.session.add_all([User(name="Test", email=f"{i}@test.local", password="unused") for i in (1, 2)])
        db.session.commit()

    def reserve(uid):
        client = app.test_client()
        with client.session_transaction() as session:
            session["_user_id"] = f"user-{uid}"
        gate.wait(timeout=10)
        return post(client, f"/user/book/{tid}", count="1", age="30").status_code

    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(reserve, [1, 2])) == [302, 302]
    with app.app_context():
        assert Booking.query.count() == 1
        assert db.session.get(Trek, tid).slots == 0



def test_static_assets_skip_session_queries(app, client):
    from sqlalchemy import event
    register_user(client)
    statements = []
    with app.app_context():
        event.listen(db.engine, "before_cursor_execute", lambda *args: statements.append(args[2]))
        for asset in ("generated-image-2.webp", "site.js", "site.css"):
            with client.get("/static/" + asset) as response:
                assert response.status_code == 200
        assert not statements
