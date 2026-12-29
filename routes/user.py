from datetime import datetime, timedelta, timezone
from routes.auth import profile
from models import Wishlist


def today():
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


from flask import render_template, request, redirect, url_for, flash
from flask_login import current_user

from models import db, User, Trek, Booking
from config import user_required


# -----------------------------
# User Dashboard
# -----------------------------

@user_required
def user_dashboard():

    bookings = Booking.query.filter_by(user_id=current_user.id, status="Booked").all()
    return render_template("user/dashboard.html", bookings=bookings, treks=available().limit(3).all())


def explore():
    search = request.args.get("search", "").strip()[:100]
    difficulty = request.args.get("difficulty", "")
    query = available()
    if search:
        query = query.filter(Trek.name.icontains(search, autoescape=True) |
                             Trek.location.icontains(search, autoescape=True))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    return render_template("user/view_treks.html", treks=query.all(), search=search, difficulty=difficulty)


def available():
    return Trek.query.filter(Trek.status == "Open", Trek.start_date > today()).order_by(Trek.start_date)


def detail(id):
    trek = db.get_or_404(Trek, id)
    saved = isinstance(current_user._get_current_object(), User) and db.session.get(Wishlist, (current_user.id, id))
    return render_template("detail.html", trek=trek, saved=saved)


@user_required
def wishlist():
    treks = Trek.query.join(Wishlist).filter(Wishlist.user_id == current_user.id).all()
    return render_template("wishlist.html", treks=treks)


@user_required
def save_trek(id):
    db.get_or_404(Trek, id)
    key = (current_user.id, id)
    if request.form.get("remove"):
        Wishlist.query.filter_by(user_id=key[0], trek_id=id).delete()
    else:
        db.session.execute(db.insert(Wishlist).prefix_with("OR IGNORE").values(user_id=key[0], trek_id=id))
    db.session.commit()
    return redirect(url_for("detail", id=id))


@user_required
def edit_profile():
    return profile()


@user_required
def book_trek(id):
    # A single SQLite write serializes both the last seat and duplicate checks.
    uid = current_user.id
    duplicate = Booking.query.filter_by(user_id=uid, trek_id=id, status="Booked").exists()
    changed = Trek.query.filter(Trek.id == id, Trek.status == "Open", Trek.slots > 0,
                                Trek.start_date > today(), ~duplicate).update(
        {Trek.slots: Trek.slots - 1}, synchronize_session=False)
    if not changed:
        db.session.rollback()
        flash("No place available or already booked.", "warning")
        return redirect(url_for("user_treks"))
    trek = db.session.get(Trek, id, populate_existing=True)
    db.session.add(Booking(user_id=uid, trek_id=id, booking_date=today(), status="Booked",
                           price=trek.price, payment="Unpaid"))
    db.session.commit()
    flash("Your place is confirmed. Payment is offline.", "success")
    return redirect(url_for("booking_history"))


@user_required
def cancel_booking(id):
    future = db.select(Trek.id).where(Trek.start_date > today(), Trek.status != "Completed")
    changed = Booking.query.filter(Booking.id == id, Booking.user_id == current_user.id,
                                   Booking.status == "Booked", Booking.trek_id.in_(future)).update(
        {Booking.status: "Cancelled"}, synchronize_session=False)
    if changed:
        booking = db.session.get(Booking, id)
        Trek.query.filter_by(id=booking.trek_id).update({Trek.slots: Trek.slots + 1})
        db.session.commit()
        flash("Booking cancelled.", "success")
    else:
        db.session.rollback()
        flash("This booking cannot be cancelled.", "warning")
    return redirect(url_for("booking_history"))


@user_required
def booking_history():
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.id.desc()).all()
    return render_template("user/history.html", bookings=bookings)


def register_user_routes(app):

    app.add_url_rule("/treks", "explore", explore)
    app.add_url_rule("/treks/<int:id>", "detail", detail)
    app.add_url_rule("/user/wishlist", "wishlist", wishlist)
    app.add_url_rule("/user/wishlist/<int:id>", "save_trek", save_trek, methods=["POST"])
    app.add_url_rule(
        "/user/dashboard",
        "user_dashboard",
        user_dashboard
    )

    app.add_url_rule(
        "/user/treks",
        "user_treks",
        user_required(explore)
    )

    app.add_url_rule(
        "/user/profile",
        "edit_profile",
        edit_profile,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/user/book/<int:id>",
        "book_trek",
        book_trek,
        methods=["POST"]
    )

    app.add_url_rule(
        "/user/cancel/<int:id>",
        "cancel_booking",
        cancel_booking,
        methods=["POST"]
    )

    app.add_url_rule(
        "/user/history",
        "booking_history",
        booking_history
    )