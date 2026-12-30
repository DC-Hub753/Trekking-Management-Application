import pytest
from models import db, Staff, Trek, AssignmentHistory
from test_foundation import add_trek, post, login
from test_round2 import actor

def seed(app):
    with app.app_context():
        db.session.add_all([
            Staff(name="Active Guide",email="active@example.test",password="unused",approved=True),
            Staff(name="Blocked Guide",email="blocked@example.test",password="unused",approved=True,blacklisted=True),
            Staff(name="Pending Guide",email="pending@example.test",password="unused"),
            Staff(name="Rejected Guide",email="rejected@example.test",password="unused",rejected=True),
            Staff(name="Other Active",email="otheractive@example.test",password="unused",approved=True)])
        db.session.commit()

def test_direct_assignment_eligibility_and_history(app,client):
    seed(app)
    tid=add_trek(app)
    login(client)
    html=client.get("/admin/treks").get_data(as_text=True)
    assert "Assign Staff" in html and "Active Guide" in html
    assert all(name not in html for name in ["Blocked Guide","Pending Guide","Rejected Guide"])
    post(client,f"/admin/treks/{tid}/assign",staff_id="1")
    with app.app_context():
        t=db.session.get(Trek,tid)
        assert t.staff_id==1 and not t.needs_assignment
        assert AssignmentHistory.query.one().staff_id==1
    assert "Assign Staff" not in client.get("/admin/treks").get_data(as_text=True)
    post(client,f"/admin/treks/{tid}/assign",staff_id="1")
    with app.app_context():assert AssignmentHistory.query.count()==1

@pytest.mark.parametrize("staff_id",["", "invalid", "2", "3", "4", "999"])
def test_invalid_staff_cannot_be_assigned(app,client,staff_id):
    seed(app)
    tid=add_trek(app)
    login(client)
    post(client,f"/admin/treks/{tid}/assign",staff_id=staff_id)
    with app.app_context():
        assert db.session.get(Trek,tid).staff_id is None
        assert AssignmentHistory.query.count()==0

@pytest.mark.parametrize("approval",["Pending","Rejected"])
def test_nonapproved_treks_hidden_and_protected(app,client,approval):
    seed(app)
    tid=add_trek(app)
    with app.app_context():
        db.session.get(Trek,tid).approval=approval
        db.session.commit()
    login(client)
    assert "Assign Staff" not in client.get("/admin/treks").get_data(as_text=True)
    post(client,f"/admin/treks/{tid}/assign",staff_id="1")
    with app.app_context():assert db.session.get(Trek,tid).staff_id is None

def test_existing_assignment_and_permissions(app,client):
    seed(app)
    tid=add_trek(app,assigned=1)
    login(client)
    post(client,f"/admin/treks/{tid}/assign",staff_id="5")
    with app.app_context():assert db.session.get(Trek,tid).staff_id==1
    actor(client,"staff")
    assert "Assign Staff" not in client.get("/staff/treks").get_data(as_text=True)
    assert post(client,f"/admin/treks/{tid}/assign",staff_id="1").status_code==302
    with app.app_context():assert AssignmentHistory.query.count()==0
    assert client.post(f"/admin/treks/{tid}/assign").status_code==400
    assert client.get(f"/admin/treks/{tid}/assign").status_code==405
