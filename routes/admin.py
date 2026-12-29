from flask import render_template, request, redirect, url_for, flash

from datetime import date
from flask import abort
from flask_login import current_user, login_required
from models import db, User, Staff, Trek, Booking, Wishlist, Admin
from config import admin_required


# -----------------------------
# Admin Dashboard
# -----------------------------

@admin_required
def admin_dashboard():

    total_users = User.query.count()

    total_staff = Staff.query.count()

    total_treks = Trek.query.count()

    total_bookings = Booking.query.count()

    return render_template(
        "admin/dashboard.html",

        total_users=total_users,

        total_staff=total_staff,

        total_treks=total_treks,

        total_bookings=total_bookings,
        paid=Booking.query.filter_by(payment='Paid').count(),
        active=Booking.query.filter_by(status='Booked').count(),
        pending=Staff.query.filter_by(approved=False, blacklisted=False).count()
    )


# -----------------------------
# Add Trek
# -----------------------------

@admin_required
def add_trek():

    return trek_form(None)


def trek_form(trek):
    if request.method == "POST":
        form = request.form
        try:
            name, location = form["name"].strip(), form["location"].strip()
            level = form["difficulty"]
            start = date.fromisoformat(form.get("start_date") or str(trek and trek.start_date))
            end = date.fromisoformat(form.get("end_date") or str(trek and trek.end_date))
            slots = int(form["slots"])
            price = int(form["price"]) if form.get("price") else None
            status = form.get("status", "Open")
            description = form.get("description", "").strip()
            if (not 1 <= len(name) <= 100 or not 1 <= len(location) <= 100
                    or level not in ("Easy", "Moderate", "Hard") or end < start
                    or not 0 <= slots <= 100000 or len(description) > 2000
                    or (price is not None and not 0 <= price <= 10000000)
                    or status not in ("Open", "Closed", "Completed")):
                raise ValueError
            if trek and "original_slots" in form:
                changed = Trek.query.filter_by(id=trek.id, slots=int(form["original_slots"])).update(
                    {Trek.slots: slots}, synchronize_session=False)
                if not changed:
                    db.session.rollback()
                    flash("Availability changed. Review the latest places before saving.", "warning")
                    return redirect(request.path)
            record = trek or Trek()
            record.name, record.location, record.difficulty = name, location, level
            record.start_date, record.end_date = start, end
            record.duration = (end - start).days + 1
            record.slots, record.status = slots, status
            record.description, record.price = description, price
            db.session.add(record)
            if trek and status == "Completed":
                Booking.query.filter_by(trek_id=trek.id, status="Booked").update({"status": "Completed"})
            db.session.commit()
            flash("Trek saved.", "success")
            return redirect(url_for("view_treks"))
        except (ValueError, KeyError):
            db.session.rollback()
            flash("Check the trek details, dates, whole rupees and available places.", "warning")
    return render_template("admin/trek_form.html", trek=trek)


# -----------------------------
# View Treks
# -----------------------------

@admin_required
def view_treks():

    search = request.args.get(
        "search",
        ""
    )

    if search:

        if search.isascii() and search.isdigit() and len(search) < 19:

            treks = Trek.query.filter(
                (Trek.id == int(search)) |
                (Trek.name.ilike(f"%{search}%")) |
                (Trek.location.ilike(f"%{search}%"))
            ).all()

        else:

            treks = Trek.query.filter(
                (Trek.name.ilike(f"%{search}%")) |
                (Trek.location.ilike(f"%{search}%"))
            ).all()

    else:

        treks = Trek.query.all()

    return render_template(
        "admin/view_treks.html",
        treks=treks,
        search=search
    )


# -----------------------------
# Edit Trek
# -----------------------------

@admin_required
def edit_trek(id):

    return trek_form(db.get_or_404(Trek, id))


# -----------------------------
# Delete Trek
# -----------------------------

@admin_required
def delete_trek(id):

    trek = db.get_or_404(Trek, id)

    if Booking.query.filter_by(trek_id=trek.id).first():
        flash("A trek with booking history cannot be deleted.", "warning")
        return redirect(url_for("view_treks"))

    if request.form.get("confirmation") != "DELETE":
        flash("Type DELETE to confirm permanent deletion.", "warning")
        return redirect(url_for("view_treks"))

    Wishlist.query.filter_by(trek_id=id).delete()
    # Recheck after acquiring SQLite's write lock, in case a booking just arrived.
    if Booking.query.filter_by(trek_id=id).first():
        db.session.rollback()
        flash("This trek now has booking history.", "warning")
        return redirect(url_for("view_treks"))
    db.session.delete(trek)

    db.session.commit()

    flash(
        "Trek Deleted Successfully",
        "success"
    )

    return redirect(
        url_for("view_treks")
    )


# -----------------------------
# View Staff
# -----------------------------

@admin_required
def view_staff():

    search = request.args.get(
        "search",
        ""
    )

    if search:

        if search.isascii() and search.isdigit() and len(search) < 19:

            staffs = Staff.query.filter(
                (Staff.id == int(search)) |
                (Staff.name.ilike(f"%{search}%")) |
                (Staff.email.ilike(f"%{search}%"))
            ).all()

        else:

            staffs = Staff.query.filter(
                (Staff.name.ilike(f"%{search}%")) |
                (Staff.email.ilike(f"%{search}%"))
            ).all()

    else:

        staffs = Staff.query.all()

    return render_template(
        "admin/accounts.html", staff_page=True,
        staffs=staffs,
        search=search
    )


# -----------------------------
# Approve Staff
# -----------------------------

@admin_required
def approve_staff(id):

    staff = db.get_or_404(Staff, id)

    staff.approved = True

    db.session.commit()

    flash(
        "Staff Approved Successfully",
        "success"
    )

    return redirect(
        url_for("view_staff")
    )


# -----------------------------
# Blacklist Staff
# -----------------------------

@admin_required
def blacklist_staff(id):

    staff = db.get_or_404(Staff, id)

    staff.blacklisted = request.form.get("restore") != "1"
    if staff.blacklisted:
        Trek.query.filter(Trek.staff_id == id, Trek.status != "Completed").update({"staff_id": None})

    db.session.commit()

    flash(
        "Staff access updated",
        "danger"
    )

    return redirect(
        url_for("view_staff")
    )


# -----------------------------
# Assign Staff
# -----------------------------

@admin_required
def assign_staff(id):

    staff = db.get_or_404(Staff, id)

    if not staff.approved or staff.blacklisted:
        abort(403)
    treks = Trek.query.filter(Trek.status != "Completed").all()

    if request.method == "POST":
        trek = next((t for t in treks if str(t.id) == request.form.get("trek_id")), None)
        if not trek:
            abort(400)

        trek.staff_id = staff.id

        db.session.commit()

        flash(
            "Staff Assigned Successfully",
            "success"
        )

        return redirect(
            url_for("view_staff")
        )

    return render_template(
        "admin/assign_staff.html",
        staff=staff,
        treks=treks
    )


# -----------------------------
# View Users
# -----------------------------

@admin_required
def view_users():

    search = request.args.get(
        "search",
        ""
    )

    if search:

        if search.isascii() and search.isdigit() and len(search) < 19:

            users = User.query.filter(
                (User.id == int(search)) |
                (User.name.ilike(f"%{search}%")) |
                (User.email.ilike(f"%{search}%"))
            ).all()

        else:

            users = User.query.filter(
                (User.name.ilike(f"%{search}%")) |
                (User.email.ilike(f"%{search}%"))
            ).all()

    else:

        users = User.query.all()

    return render_template(
        "admin/accounts.html", staff_page=False,
        users=users,
        search=search
    )


# -----------------------------
# Blacklist User
# -----------------------------

@admin_required
def blacklist_user(id):

    user = db.get_or_404(User, id)

    user.is_blacklisted = request.form.get("restore") != "1"

    db.session.commit()

    flash(
        "Customer access updated",
        "danger"
    )

    return redirect(
        url_for("view_users")
    )


# -----------------------------
# View Bookings
# -----------------------------

@admin_required
def view_bookings():

    bookings = Booking.query.all()

    return render_template(
        "admin/view_bookings.html",
        bookings=bookings
    )


# -----------------------------
# Route Registration
# -----------------------------

@login_required
def payment(id):
    booking = db.get_or_404(Booking, id)
    admin = isinstance(current_user._get_current_object(), Admin)
    if not admin and not (isinstance(current_user._get_current_object(), Staff)
                          and booking.trek and booking.trek.staff_id == current_user.id):
        abort(403)
    target = request.form.get("payment")
    if target == "Refunded" and not admin:
        abort(403)
    if target == "Paid" and booking.status != "Cancelled" and booking.payment in (None, "Unpaid"):
        booking.payment = "Paid"
    elif target == "Refunded" and booking.payment == "Paid":
        booking.payment = "Refunded"
    else:
        abort(400)
    db.session.commit()
    flash("Offline payment record updated.", "success")
    return redirect(url_for("view_bookings") if admin else url_for("participants", id=booking.trek_id))


def register_admin_routes(app):
    app.add_url_rule("/bookings/<int:id>/payment", "payment", payment, methods=["POST"])

    app.add_url_rule(
        "/admin/dashboard",
        "admin_dashboard",
        admin_dashboard
    )

    app.add_url_rule(
        "/admin/add-trek",
        "add_trek",
        add_trek,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/admin/treks",
        "view_treks",
        view_treks
    )

    app.add_url_rule(
        "/admin/edit-trek/<int:id>",
        "edit_trek",
        edit_trek,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/admin/delete-trek/<int:id>",
        "delete_trek",
        delete_trek,
        methods=["POST"]
    )

    app.add_url_rule(
        "/admin/staff",
        "view_staff",
        view_staff
    )

    app.add_url_rule(
        "/admin/approve-staff/<int:id>",
        "approve_staff",
        approve_staff,
        methods=["POST"]
    )

    app.add_url_rule(
        "/admin/blacklist-staff/<int:id>",
        "blacklist_staff",
        blacklist_staff,
        methods=["POST"]
    )

    app.add_url_rule(
        "/admin/assign-staff/<int:id>",
        "assign_staff",
        assign_staff,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/admin/users",
        "view_users",
        view_users
    )

    app.add_url_rule(
        "/admin/blacklist-user/<int:id>",
        "blacklist_user",
        blacklist_user,
        methods=["POST"]
    )

    app.add_url_rule(
        "/admin/bookings",
        "view_bookings",
        view_bookings
    )