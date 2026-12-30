import pytest
from flask_migrate import upgrade
from sqlalchemy import inspect, text

from app_factory import create_app
from models import db


def migration_target():
    return create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"}, initialize=False)


def test_blank_database():
    with migration_target().app_context():
        assert not inspect(db.engine).get_table_names()
        upgrade()
        assert set(inspect(db.engine).get_table_names()) == set(db.metadata.tables) | {"alembic_version"}


def test_adopt_existing_records():
    with migration_target().app_context():
        upgrade(revision="0001")
        with db.engine.begin() as conn:
            conn.execute(text("DROP TABLE alembic_version"))
        with db.engine.begin() as conn:
            conn.execute(text("INSERT INTO admins VALUES (3, 'original', 'preserved')"))
        upgrade()
        upgrade()
        assert db.session.execute(text("SELECT id, username, password FROM admins")).all() == [(3, "original", "preserved")]
        assert db.session.scalar(text("SELECT version_num FROM alembic_version")) == "0007"


def test_partial_database_refused():
    with migration_target().app_context():
        with db.engine.begin() as conn:
            conn.execute(text("CREATE TABLE users (legacy TEXT)"))
        with pytest.raises(SystemExit, match="1"):
            upgrade()
        assert "admins" not in inspect(db.engine).get_table_names()
        assert db.session.scalar(text("SELECT version_num FROM alembic_version")) is None


def test_individual_reservation_upgrade():
    from models import Booking
    with migration_target().app_context():
        upgrade(revision="0002")
        with db.engine.begin() as conn:
            conn.execute(text("INSERT INTO users (id,name,email,password) VALUES (1,'Asha','a@example.test','hash')"))
            conn.execute(text("INSERT INTO bookings (id,user_id,price,status,payment) VALUES (5,1,399,'Booked','Paid')"))
        upgrade()
        upgrade()
        booking = db.session.get(Booking, 5)
        assert booking.total == 399 and booking.payment == "Paid"
        assert [(p.name,p.age) for p in booking.participants] == [("Asha", None)]


def test_published_trek_and_assignment_import_preserved():
    from models import Staff,Trek,AssignmentHistory
    with migration_target().app_context():
        upgrade(revision="0004")
        with db.engine.begin() as conn:
            conn.execute(text("INSERT INTO staff (id,name,email,password,approved) VALUES (1,'Original','old@example.test','hash',1)"))
            conn.execute(text("INSERT INTO treks (id,name,location,staff_id,status,slots,creator_id) VALUES (4,'Published','Pune',1,'Open',6,1)"))
        upgrade()
        t=db.session.get(Trek,4)
        assert t.approval=="Approved" and t.staff_id==1 and t.creator_id==1 and t.slots==6
        assert AssignmentHistory.query.one().staff_id==1
        assert db.session.get(Staff,1).base_location is None
