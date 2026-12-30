from io import BytesIO
from PIL import Image
from models import db, Trek, Booking, Staff, User
from test_foundation import login, post, register_user, add_trek, csrf

def test_partial_payment(app,client):
    tid=add_trek(app)
    with app.app_context():
        db.session.get(Trek,tid).price=251
        db.session.commit()
    register_user(client)
    post(client,f"/user/book/{tid}",count="1",age="25",preference="Advance",method="UPI")
    with app.app_context():
        b=Booking.query.one()
        assert b.initial_due==51 and b.outstanding==251 and b.payment=="Unpaid"
    login(client)
    post(client,"/bookings/1/payment",amount="51")
    with app.app_context():
        b=Booking.query.one()
        assert b.amount_paid==51 and b.outstanding==200 and b.payment=="Partially Paid"
    assert post(client,"/bookings/1/payment",amount="201").status_code==400
    post(client,"/bookings/1/payment",amount="200")
    with app.app_context(): assert Booking.query.one().payment=="Paid"
    post(client,"/bookings/1/refund",reason="Refund verified offline")
    with app.app_context(): assert Booking.query.one().refunded==251

def test_management_filters(app,client):
    tid=add_trek(app)
    register_user(client)
    post(client,f"/user/book/{tid}",count="1",age="25")
    login(client)
    for q in ["Test User","Test trail","1"]:
        assert b"Test User" in client.get("/admin/bookings?search="+q).data
    assert b"No matching" in client.get("/admin/bookings?search=absent").data
    assert b"Test User" not in client.get("/admin/bookings?payment=Refunded").data
    for q in ["Test User","user@example.test","1"]:
        assert b"Test User" in client.get("/admin/users?search="+q).data
    for q in ["Test trail","Test location"]:
        assert b"Test trail" in client.get("/admin/treks?search="+q).data
    assert b"Macro" not in client.get("/admin/treks").data

def test_staff_create_and_upload(app,client,tmp_path):
    app.instance_path=str(tmp_path)
    with app.app_context():
        db.session.add(Staff(name="Guide",email="g@example.test",password="unused",approved=True))
        db.session.commit()
    with client.session_transaction() as s:s["_user_id"]="staff-1"
    image=BytesIO()
    Image.new("RGB",(2000,1000),"green").save(image,"PNG")
    image.seek(0)
    result=client.post("/staff/create",data=dict(csrf_token=csrf(client),name="Hill",location="Town",
      start_date="2038-01-01",end_date="2038-01-01",price="500",slots="10",difficulty="Easy",
      cover=(image,"hill.png")),content_type="multipart/form-data")
    assert result.status_code==302
    with app.app_context():
        t=Trek.query.one()
        assert t.staff_id is None and t.creator_id==1 and t.approval=="Pending"
        with Image.open(tmp_path/"covers"/t.cover) as photo: assert photo.width==1600
        cover=t.cover
    assert client.get("/covers/"+cover).status_code==200
    assert app.test_client().get("/covers/"+cover).status_code==404
    with app.app_context():
        db.session.add(User(name="Customer",email="x@example.test",password="unused"))
        db.session.commit()
    with client.session_transaction() as s:s["_user_id"]="user-1"
    assert client.get("/staff/create").status_code==302
