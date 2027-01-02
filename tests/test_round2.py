import json
from pathlib import Path
from datetime import date,timedelta

import pytest
from models import db,User,Staff,Trek,Booking,AssignmentHistory
from test_foundation import post,login,register_user,add_trek

def actor(client,role,id=1):
    with client.session_transaction() as session:
        session["_user_id"]=f"{role}-{id}"

def guide(app):
    with app.app_context():
        db.session.add_all([Staff(name="Guide",email="guide@example.test",password="unused",approved=True),
                            Staff(name="Other",email="other@example.test",password="unused",approved=True)])
        db.session.commit()

def submit(client,name="Private hill"):
    return post(client,"/staff/create",name=name,location="Pune",difficulty="Easy",
                start_date=str(date.today()+timedelta(days=40)),
                end_date=str(date.today()+timedelta(days=40)),price="499",slots="10")

def test_submission_rejection_resubmission_approval(app,client):
    guide(app)
    actor(client,"staff")
    assert submit(client).status_code==302
    with app.app_context():
        t=Trek.query.one()
        assert t.approval=="Pending" and t.staff_id is None
        tid=t.id
    assert b"Private hill" in client.get("/staff/treks").data
    actor(client,"staff",2)
    assert client.get(f"/treks/{tid}").status_code==404
    assert b"Private hill" not in client.get("/staff/treks").data
    anon=app.test_client()
    assert anon.get(f"/treks/{tid}").status_code==404
    assert b"Private hill" not in anon.get("/treks").data
    register_user(anon)
    assert post(anon,f"/user/wishlist/{tid}").status_code==404
    post(anon,f"/user/book/{tid}",count="1",age="25")
    with app.app_context():
        assert Booking.query.count()==0 and db.session.get(Trek,tid).slots==10
    actor(client,"admin")
    assert post(client,f"/admin/treks/{tid}/review",decision="Reject").status_code==400
    post(client,f"/admin/treks/{tid}/review",decision="Reject",reason="Clarify meeting arrangements")
    actor(client,"staff")
    assert b"Clarify meeting" in client.get(f"/staff/update/{tid}").data
    assert submit(client,"Second").status_code==302
    # Resubmit the original through its existing edit route.
    data=dict(name="Private hill",location="Pune",difficulty="Easy",start_date=str(date.today()+timedelta(days=40)),
              end_date=str(date.today()+timedelta(days=40)),price="499",slots="10")
    post(client,f"/staff/update/{tid}",**data)
    actor(client,"admin")
    post(client,f"/admin/treks/{tid}/review-approve")
    with app.app_context():
        t=db.session.get(Trek,tid)
        assert t.approval=="Approved" and t.staff_id==1
    assert anon.get(f"/treks/{tid}").status_code==200
    post(anon,f"/user/book/{tid}",count="1",age="25")
    with app.app_context():assert Booking.query.count()==1

def test_unassignment_revokes_creator_and_customer_access(app,client):
    guide(app)
    tid=add_trek(app,assigned=1)
    with app.app_context():
        db.session.get(Trek,tid).creator_id=1
        db.session.commit()
    register_user(client)
    post(client,f"/user/book/{tid}",count="1",age="25")
    actor(client,"staff")
    assert client.get("/bookings/1").status_code==200
    assert client.get("/admin/account/user/1").status_code==200
    actor(client,"admin")
    post(client,f"/admin/treks/{tid}/unassign")
    actor(client,"staff")
    assert client.get("/bookings/1").status_code==404
    assert client.get("/admin/account/user/1").status_code==403
    assert client.get(f"/staff/update/{tid}").status_code==302
    assert post(client,"/bookings/1/payment",amount="1").status_code==403
    with app.app_context():
        assert db.session.get(Trek,tid).creator_id==1
        assert db.session.get(Trek,tid).needs_assignment
        assert Booking.query.count()==1
    actor(client,"admin")
    post(client,"/admin/assign-staff/2",trek_id=str(tid))
    actor(client,"staff",2)
    assert client.get("/bookings/1").status_code==200

def test_staff_customer_history_is_scoped(app,client):
    guide(app)
    tid=add_trek(app,assigned=1)
    other=add_trek(app,assigned=2)
    register_user(client)
    for t in [tid,other]:post(client,f"/user/book/{t}",count="1",age="25")
    actor(client,"staff")
    page=client.get("/admin/account/user/1").data
    assert b"/bookings/1" in page and b"/bookings/2" not in page
    assert b"Block access" not in page
    assert client.get("/admin/account/staff/1").status_code==403

@pytest.mark.parametrize("phone",["","123456789","12345678901","+919876543210","abcdefghij","98765 43210"])
def test_invalid_phone_registration(client,phone):
    response=post(client,"/register-user",name="A",email="a@example.test",password="Hiking88!",phone=phone)
    assert response.status_code==200
    assert b"exactly 10 numeric digits" in response.data

def test_staff_professional_review_and_edit(app,client):
    data=dict(name="Applicant",email="staff@example.test",phone="9876543210",password="Hiking88!",
              base_location="Pune",experience="5 years",qualifications="First aid",introduction="Weekend guide")
    assert post(client,"/register-staff",**data).status_code==302
    login(client)
    assert b"First aid" in client.get("/admin/account/staff/1").data
    assert post(client,"/admin/reject-staff/1").status_code==400
    post(client,"/admin/reject-staff/1",reason="Add certification details")
    assert b"Add certification" in client.get("/admin/account/staff/1").data
    post(client,"/admin/staff/1/edit",**{**data,"phone":"short"})
    with app.app_context():assert Staff.query.one().phone=="9876543210"
    post(client,"/admin/staff/1/edit",**{**data,"base_location":"Mumbai"})
    with app.app_context():assert Staff.query.one().base_location=="Mumbai"

def test_destination_assets_and_upload_priority(app):
    from routes.photos import photo
    names=["Vetal Tekdi","Nandi Hills","Nag Tibba","Sinhagad Fort","Ananthagiri","Dayara Bugyal","Goecha La","Hampta Pass","Valley of Flowers"]
    urls=[photo(Trek(name=n))["url"] for n in names]
    assert len(set(urls))==9
    for url in urls:assert (Path(app.root_path)/url.lstrip("/")).exists()
    assert photo(Trek(name="Vetal Tekdi",cover="custom.webp"))["url"]=="/covers/custom.webp"
    assert photo(Trek(name="Unknown"))["url"]=="/static/neutral-cover.svg"


def test_block_removes_upcoming_assignments_and_preserves_history(app,client):
    guide(app)
    future=add_trek(app,assigned=1)
    past=add_trek(app,assigned=1)
    with app.app_context():
        t=db.session.get(Trek,past)
        t.start_date=date.today()-timedelta(days=20)
        t.status="Completed"
        db.session.add(AssignmentHistory(trek_id=future,staff_id=1,started=__import__("datetime").datetime.now()))
        db.session.commit()
    actor(client,"admin")
    post(client,"/admin/blacklist-staff/1")
    with app.app_context():
        assert db.session.get(Trek,future).staff_id is None
        assert db.session.get(Trek,future).needs_assignment
        assert db.session.get(Trek,past).staff_id==1
        assert AssignmentHistory.query.one().ended is not None

def test_unrelated_user_cannot_read_booking(app,client):
    tid=add_trek(app)
    register_user(client)
    post(client,f"/user/book/{tid}",count="1",age="25")
    with app.app_context():
        db.session.add(User(name="Other",email="other@example.test",password="unused"))
        db.session.commit()
    assert client.get("/bookings/1").status_code==200
    actor(client,"user",2)
    assert client.get("/bookings/1").status_code==404

def test_profile_phone_validation(app,client):
    register_user(client)
    post(client,"/user/profile",name="Test User",email="user@example.test",phone="12345")
    with app.app_context():assert User.query.one().phone=="0000000000"
    post(client,"/user/profile",name="Test User",email="user@example.test",phone="9876543210")
    with app.app_context():assert User.query.one().phone=="9876543210"
