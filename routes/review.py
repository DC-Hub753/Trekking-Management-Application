"""Account review, trek approval and current assignment authority."""
from datetime import datetime, timezone
from flask import request, render_template, redirect, url_for, abort, flash
from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from models import db, Staff, User, Admin, Trek, Booking, AssignmentHistory
from config import admin_required, staff_required


def reason():
    text=request.form.get("reason","").strip()
    if not 1<=len(text)<=500:
        abort(400,"A reason of up to 500 characters is required.")
    return text


def assign(trek, staff_id):
    if staff_id is not None:
        staff=db.get_or_404(Staff,staff_id)
        if not staff.approved or staff.blacklisted or trek.approval!="Approved":
            abort(400)
    if trek.staff_id==staff_id:
        return
    now=datetime.now(timezone.utc).replace(tzinfo=None)
    for record in AssignmentHistory.query.filter_by(trek_id=trek.id,ended=None):
        record.ended=now
    trek.staff_id=staff_id
    trek.needs_assignment=staff_id is None and trek.approval=="Approved" and trek.status not in ("Completed","Cancelled")
    if staff_id:
        db.session.add(AssignmentHistory(trek_id=trek.id,staff_id=staff_id,started=now))


@admin_required
def unassign(id):
    trek=db.get_or_404(Trek,id)
    assign(trek,None)
    db.session.commit()
    flash("Staff unassigned. Operational access revoked.","success")
    return redirect(url_for("edit_trek",id=id))


@admin_required
def review_trek(id):
    trek=db.get_or_404(Trek,id)
    if trek.approval=="Approved":
        abort(400)
    decision=request.form.get("decision")
    if decision=="Approve":
        trek.approval="Approved"
        trek.review_reason=None
        assign(trek,trek.creator_id)
    elif decision=="Reject":
        trek.approval="Rejected"
        trek.review_reason=reason()
    else:
        abort(400)
    db.session.commit()
    flash("Submission "+trek.approval.lower()+".","success")
    return redirect(url_for("edit_trek",id=id))


@admin_required
def edit_staff(id):
    from routes.auth import account_fields,professional_fields
    a=db.get_or_404(Staff,id)
    if request.method=="POST":
        try:
            fields=account_fields(a,require_current=False)
            fields.update(professional_fields())
            for key,value in fields.items():setattr(a,key,value)
            db.session.commit()
            flash("Staff information saved.","success")
            return redirect(url_for("account_detail",kind="staff",id=id))
        except (ValueError, IntegrityError) as error:
            db.session.rollback()
            flash(str(error) if isinstance(error,ValueError) else "Email already registered.","warning")
    return render_template("manage/edit_staff.html",a=a)


@staff_required
def help_page():
    return render_template("staff/help.html")


def photo_credits():
    from routes.photos import SOURCES
    return render_template("photo_credits.html",sources=SOURCES)


@admin_required
def approve_trek(id):
    trek=db.get_or_404(Trek,id)
    if trek.approval=="Approved":abort(400)
    trek.approval="Approved"
    trek.review_reason=None
    assign(trek,trek.creator_id)
    db.session.commit()
    flash("Trek approved and assigned.","success")
    return redirect(url_for("edit_trek",id=id))


@admin_required
def assign_from_list(id):
    trek = db.get_or_404(Trek, id)
    staff_id = request.form.get("staff_id", type=int)
    eligible = Staff.query.filter(
        Staff.id == staff_id, Staff.approved.is_(True),
        Staff.blacklisted.is_not(True), Staff.rejected.is_not(True)
    ).exists()
    # Acquire the write lock and recheck eligibility before changing assignment.
    changed = Trek.query.filter(
        Trek.id == id, Trek.approval == "Approved", Trek.staff_id.is_(None), eligible
    ).update({Trek.needs_assignment: Trek.needs_assignment}, synchronize_session=False)
    if not changed:
        db.session.rollback()
        flash("Assignment unavailable. Refresh the list and select an approved, active staff member.", "warning")
        return redirect(url_for("view_treks"))
    assign(trek, staff_id)
    db.session.commit()
    flash("Staff assigned successfully.", "success")
    return redirect(url_for("view_treks"))


def register(app):
    app.add_url_rule("/admin/treks/<int:id>/assign", "assign_from_list", assign_from_list, methods=["POST"])
    app.add_url_rule("/admin/treks/<int:id>/review-approve","approve_trek",approve_trek,methods=["POST"])
    app.add_url_rule("/photo-credits","photo_credits",photo_credits)
    app.add_url_rule("/admin/treks/<int:id>/review","review_trek",review_trek,methods=["POST"])
    app.add_url_rule("/admin/treks/<int:id>/unassign","unassign",unassign,methods=["POST"])
    app.add_url_rule("/admin/staff/<int:id>/edit","edit_staff_information",edit_staff,methods=["GET","POST"])
    app.add_url_rule("/staff/help","staff_help",help_page)
