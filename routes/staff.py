from flask import render_template, request, redirect, url_for, flash
from flask_login import current_user

from models import db, Staff, Trek, Booking
from config import staff_required
from routes.auth import profile


# -----------------------------
# Staff Dashboard
# -----------------------------

@staff_required
def staff_dashboard():

    treks = Trek.query.filter_by(
        staff_id=current_user.id
    ).all()

    trek_data = []

    for trek in treks:

        registered_users = Booking.query.filter_by(
            trek_id=trek.id,
            status="Booked"
        ).count()

        trek_data.append({
            "trek": trek,
            "registered_users": registered_users
        })

    return render_template(
        "staff/dashboard.html",
        trek_data=trek_data
    )


# -----------------------------
# Assigned Treks
# -----------------------------

@staff_required
def staff_treks():

    treks = Trek.query.filter_by(
        staff_id=current_user.id
    ).all()

    return render_template(
        "staff/assigned_treks.html",
        treks=treks
    )


# -----------------------------
# Update Trek
# -----------------------------

@staff_required
def update_trek(id):

    trek = db.get_or_404(Trek, id)

    # Only assigned staff can update

    if trek.staff_id != current_user.id:

        flash(
            "You are not assigned to this trek.",
            "danger"
        )

        return redirect(
            url_for("staff_treks")
        )

    if request.method == "POST":

        slots = request.form.get("slots", type=int)
        status = request.form.get("status")
        if slots is None or not 0 <= slots <= 100000 or status not in ("Open", "Closed", "Completed"):
            flash("Check the available places and status.", "warning")
            return redirect(request.path)
        original = request.form.get("original_slots", trek.slots, type=int)
        if not Trek.query.filter_by(id=id, staff_id=current_user.id, slots=original).update(
                {"slots": slots, "status": status}, synchronize_session=False):
            db.session.rollback()
            flash("The trek changed. Review it before saving.", "warning")
            return redirect(request.path)
        if status == "Completed":
            Booking.query.filter_by(trek_id=id, status="Booked").update({"status": "Completed"})

        db.session.commit()

        flash(
            "Trek Updated Successfully",
            "success"
        )

        return redirect(
            url_for("staff_treks")
        )

    return render_template(
        "staff/update_trek.html",
        trek=trek
    )


# -----------------------------
# Participants
# -----------------------------

@staff_required
def participants(id):

    trek = db.get_or_404(Trek, id)

    # Only assigned staff can view participants

    if trek.staff_id != current_user.id:

        flash(
            "You are not assigned to this trek.",
            "danger"
        )

        return redirect(
            url_for("staff_treks")
        )

    bookings = Booking.query.filter(Booking.trek_id == id, Booking.status != "Cancelled").all()

    return render_template(
        "staff/participants.html",
        bookings=bookings, trek=trek
    )


# -----------------------------
# Edit Staff Profile
# -----------------------------

@staff_required
def edit_staff_profile():

    return profile()


def register_staff_routes(app):

    app.add_url_rule(
        "/staff/dashboard",
        "staff_dashboard",
        staff_dashboard
    )

    app.add_url_rule(
        "/staff/treks",
        "staff_treks",
        staff_treks
    )

    app.add_url_rule(
        "/staff/update/<int:id>",
        "update_trek",
        update_trek,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/staff/participants/<int:id>",
        "participants",
        participants
    )

    app.add_url_rule(
        "/staff/profile",
        "edit_staff_profile",
        edit_staff_profile,
        methods=["GET", "POST"]
    )