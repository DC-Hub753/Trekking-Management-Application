"""Compact operational views with explicit role scoping."""
from flask import request, render_template, abort, redirect, flash, url_for
from flask_login import current_user, login_required
from models import db, Admin, Staff, User, Trek, Booking
from config import staff_required, admin_required

def operator():
    if not isinstance(current_user._get_current_object(), (Admin, Staff)):
        abort(403)

def bookings_query():
    operator()
    query = Booking.query.join(Trek).join(User)
    if isinstance(current_user._get_current_object(), Staff):
        query = query.filter(Trek.staff_id == current_user.id)
    return query

@login_required
def booking_table(trek_id=None):
    query = bookings_query()
    if trek_id:
        if isinstance(current_user._get_current_object(), Staff) and db.get_or_404(Trek,trek_id).staff_id != current_user.id:
            abort(403)
        query=query.filter(Booking.trek_id==trek_id)
    q=request.args.get("search","").strip()[:100]
    if q:
        clauses=[User.name.icontains(q,autoescape=True), Trek.name.icontains(q,autoescape=True)]
        if q.isascii() and q.isdigit() and len(q)<19: clauses.append(Booking.id==int(q))
        query=query.filter(db.or_(*clauses))
    for key,column in [("trek",Booking.trek_id),("status",Booking.status),("payment",Booking.payment)]:
        if request.args.get(key): query=query.filter(column==request.args[key])
    ordering={"newest":Booking.id.desc(),"oldest":Booking.id,"trek":Trek.name}
    query=query.order_by(ordering.get(request.args.get("sort"),db.case((Trek.start_date>=db.func.date("now"),0),else_=1)),Trek.start_date,Booking.id)
    return render_template("manage/bookings.html",page=query.paginate(per_page=20,error_out=False),
                           treks=Trek.query.filter(Trek.staff_id==current_user.id).all() if isinstance(current_user._get_current_object(),Staff) else Trek.query.all())

@login_required
def booking_detail(id):
    if isinstance(current_user._get_current_object(),User):
        b=Booking.query.filter_by(id=id,user_id=current_user.id).first_or_404()
    else:
        b=bookings_query().filter(Booking.id==id).first_or_404()
    return render_template("manage/booking.html",b=b)

@login_required
def trek_table():
    operator()
    query=Trek.query
    if isinstance(current_user._get_current_object(),Staff): query=query.filter(db.or_(Trek.staff_id==current_user.id,db.and_(Trek.creator_id==current_user.id,Trek.approval!='Approved')))
    q=request.args.get("search","").strip()[:100]
    if q: query=query.filter(Trek.name.icontains(q,autoescape=True)|Trek.location.icontains(q,autoescape=True))
    for key,column in [("status",Trek.status),("difficulty",Trek.difficulty),("approval",Trek.approval)]:
        if request.args.get(key): query=query.filter(column==request.args[key])
    sort={"newest":Trek.id.desc(),"name":Trek.name,"price":Trek.price}
    page=query.order_by(sort.get(request.args.get("sort"),Trek.start_date),Trek.id).paginate(per_page=20,error_out=False)
    slots=dict(db.session.query(Booking.trek_id,db.func.count()).join(Booking.participants).filter(Booking.status!="Cancelled").group_by(Booking.trek_id).all())
    eligible_staff = Staff.query.filter(
        Staff.approved.is_(True), Staff.blacklisted.is_not(True), Staff.rejected.is_not(True)
    ).order_by(Staff.name, Staff.id).all() if isinstance(current_user._get_current_object(), Admin) else []
    return render_template("manage/treks.html",page=page,reserved=slots,eligible_staff=eligible_staff)

@staff_required
def create_trek():
    from routes.admin import trek_form
    return trek_form(None)

@admin_required
def refund(id):
    from routes.admin import payment
    # Refund uses the same verified amount semantics and keeps unknown history unknown.
    b=db.get_or_404(Booking,id)
    if b.payment not in ("Paid","Partially Paid"): abort(400)
    from routes.review import reason
    b.refund_reason=reason()
    b.refunded=b.amount_paid
    b.payment="Refunded"
    db.session.commit()
    flash("Offline refund recorded.","success")
    return redirect(url_for("booking_detail",id=id))

@admin_required
def accounts(staff=False):
    model=Staff if staff else User
    query=model.query
    q=request.args.get("search","").strip()[:100]
    if q:
        terms=[model.name.icontains(q,autoescape=True),model.email.icontains(q,autoescape=True)]
        if q.isascii() and q.isdigit() and len(q)<19: terms.append(model.id==int(q))
        query=query.filter(db.or_(*terms))
    status=request.args.get("status")
    blocked=model.blacklisted if staff else model.is_blacklisted
    if status=="blocked": query=query.filter(blocked==True)
    if status=="active":
        query=query.filter(blocked==False)
        if staff: query=query.filter(Staff.approved==True)
    if staff and status=="pending": query=query.filter(Staff.approved==False,Staff.rejected==False)
    if staff and status=="rejected": query=query.filter(Staff.rejected==True)
    page=query.order_by(model.id).paginate(per_page=20,error_out=False)
    totals=dict(db.session.query(Trek.staff_id,db.func.count()).group_by(Trek.staff_id).all()) if staff else dict(db.session.query(Booking.user_id,db.func.count()).group_by(Booking.user_id).all())
    return render_template("manage/accounts.html",page=page,staff=staff,totals=totals)

@login_required
def account_detail(kind,id):
    if kind not in ("staff","user"): abort(404)
    a=db.get_or_404(Staff if kind=="staff" else User,id)
    from routes.user import today
    from models import AssignmentHistory
    admin=isinstance(current_user._get_current_object(),Admin)
    if not admin:
        if kind!="user":abort(403)
        bookings=bookings_query().filter(Booking.user_id==id).all()
        if not bookings:abort(403)
    else:
        bookings=Booking.query.filter_by(user_id=id).order_by(Booking.id.desc()).all() if kind=="user" else []
    treks=Trek.query.filter_by(staff_id=id).order_by(Trek.start_date).all() if kind=="staff" else []
    history=AssignmentHistory.query.filter_by(staff_id=id).order_by(AssignmentHistory.id.desc()).all() if kind=="staff" else []
    return render_template("manage/account.html",a=a,staff=kind=="staff",admin=admin,
                           bookings=bookings,treks=treks,history=history, completed_count=len({t.id for t in treks+[h.trek for h in history] if t.status=="Completed"}), created=Trek.query.filter_by(creator_id=id).all() if kind=="staff" else [])

@admin_required
def reject_staff(id):
    a=db.get_or_404(Staff,id)
    if a.approved: abort(400)
    from routes.review import reason
    a.rejection_reason=reason()
    a.rejected=True
    db.session.commit()
    flash("Application rejected.","info")
    return redirect(url_for("view_staff"))

@admin_required
def cancel_reservation(id):
    b=db.get_or_404(Booking,id)
    from routes.review import reason
    text=reason()
    changed=Booking.query.filter_by(id=id,status="Booked").update({"status":"Cancelled","cancellation_reason":text},synchronize_session=False)
    if changed:
        Trek.query.filter_by(id=b.trek_id).update({Trek.slots:Trek.slots+b.participant_count})
        db.session.commit()
    return redirect(url_for("booking_detail",id=id))

@admin_required
def cancel_trek(id):
    t=db.get_or_404(Trek,id)
    from routes.review import reason
    text=reason()
    if t.approval!="Approved" or t.status in ("Completed","Cancelled"):abort(400)
    for b in Booking.query.filter_by(trek_id=id,status="Booked").all():
        b.status="Cancelled"
        b.cancellation_reason=text
        t.slots=(t.slots or 0)+b.participant_count
    t.status="Cancelled"
    db.session.commit()
    flash("Trek and active reservations cancelled.","success")
    return redirect(url_for("edit_trek",id=id))

def register(app):
    app.add_url_rule("/admin/cancel-trek/<int:id>","cancel_trek",cancel_trek,methods=["POST"])
    app.view_functions["view_staff"]=lambda: accounts(True)
    app.view_functions["view_users"]=accounts
    app.add_url_rule("/admin/account/<kind>/<int:id>","account_detail",account_detail)
    app.add_url_rule("/admin/reject-staff/<int:id>","reject_staff",reject_staff,methods=["POST"])
    app.add_url_rule("/bookings/<int:id>/cancel","admin_cancel_reservation",cancel_reservation,methods=["POST"])
    app.add_url_rule("/bookings/<int:id>/refund","refund",refund,methods=["POST"])
    app.view_functions["view_bookings"]=booking_table
    app.view_functions["view_treks"]=trek_table
    app.view_functions["staff_treks"]=trek_table
    app.add_url_rule("/staff/bookings","staff_bookings",booking_table)
    app.add_url_rule("/staff/payments","staff_payments",booking_table)
    app.add_url_rule("/staff/create","staff_create",create_trek,methods=["GET","POST"])
    app.add_url_rule("/bookings/<int:id>","booking_detail",booking_detail)
