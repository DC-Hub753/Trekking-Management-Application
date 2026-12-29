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

    treks = Trek.query.filter(db.or_(Trek.staff_id==current_user.id,Trek.creator_id==current_user.id)).all()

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
        trek_data=trek_data,
        bookings=Booking.query.join(Trek).filter(db.or_(Trek.staff_id==current_user.id,Trek.creator_id==current_user.id)).all()
    )


# -----------------------------
# Assigned Treks
# -----------------------------

@staff_required
def staff_treks():

    treks = Trek.query.filter(db.or_(Trek.staff_id==current_user.id,Trek.creator_id==current_user.id)).all()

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

    if trek.staff_id != current_user.id and trek.creator_id != current_user.id:

        flash(
            "You are not assigned to this trek.",
            "danger"
        )

        return redirect(
            url_for("staff_treks")
        )

    from routes.admin import trek_form
    return trek_form(trek)

# -----------------------------
# Participants
# -----------------------------

@staff_required
def participants(id):

    trek = db.get_or_404(Trek, id)

    # Only assigned staff can view participants

    if trek.staff_id != current_user.id and trek.creator_id != current_user.id:

        flash(
            "You are not assigned to this trek.",
            "danger"
        )

        return redirect(
            url_for("staff_treks")
        )

    from routes.manage import booking_table
    return booking_table(id)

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