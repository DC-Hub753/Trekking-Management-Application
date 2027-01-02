from datetime import datetime, timedelta, timezone
from flask import render_template, request, redirect, url_for, flash
from flask_login import current_user

from models import db, User, Trek, Booking, Wishlist, Participant
from routes.auth import profile
from config import user_required


def today():
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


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
    return Trek.query.filter(Trek.approval == "Approved", Trek.status == "Open", Trek.start_date > today()).order_by(Trek.start_date)


def detail(id):
    trek = db.get_or_404(Trek, id)
    if trek.approval != "Approved":
        from flask import abort
        from models import Admin,Staff
        actor=current_user._get_current_object()
        if not isinstance(actor,Admin) and not (isinstance(actor,Staff) and trek.creator_id==actor.id):
            abort(404)
    saved = isinstance(current_user._get_current_object(), User) and db.session.get(Wishlist, (current_user.id, id))
    booked = isinstance(current_user._get_current_object(), User) and Booking.query.filter_by(
        user_id=current_user.id, trek_id=id, status="Booked").first()
    return render_template("detail.html", trek=trek, saved=saved, booked=booked)


@user_required
def wishlist():
    treks = Trek.query.join(Wishlist).filter(Wishlist.user_id == current_user.id,Trek.approval=='Approved').all()
    return render_template("wishlist.html", treks=treks)


@user_required
def save_trek(id):
    trek=db.get_or_404(Trek, id)
    if trek.approval!="Approved":
        from flask import abort
        abort(404)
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
    count = request.form.get("count", type=int)
    names = [current_user.name] + [s.strip() for s in request.form.getlist("guest_name")]
    ages = request.form.getlist("age")
    if (not count or count != len(names) or count != len(ages)
            or any(not 1 <= len(name) <= 100 for name in names)
            or any(not age.isascii() or not age.isdigit() or len(age) > 3
                   or not 1 <= int(age) <= 120 for age in ages)):
        flash("Enter a name and age from 1 to 120 for every participant.", "warning")
        return redirect(url_for("detail", id=id))

    preference = request.form.get("preference", "Full")
    method = request.form.get("method", "Cash")
    if preference not in ("Full", "Advance") or method not in ("UPI", "Cash", "Bank transfer"):
        flash("Choose a valid offline payment preference.", "warning")
        return redirect(url_for("detail", id=id))
    # The duplicate check and seat allocation share the same SQLite write.
    uid = current_user.id
    duplicate = Booking.query.filter_by(user_id=uid, trek_id=id, status="Booked").exists()
    changed = Trek.query.filter(Trek.id == id, Trek.approval == 'Approved', Trek.status == "Open", Trek.slots >= count,
                                Trek.start_date > today(), ~duplicate).update(
        {Trek.slots: Trek.slots - count}, synchronize_session=False)
    if not changed:
        db.session.rollback()
        flash("Not enough places available or already booked.", "warning")
        return redirect(url_for("user_treks"))
    trek = db.session.get(Trek, id, populate_existing=True)
    booking = Booking(user_id=uid, trek_id=id, booking_date=today(), status="Booked",
                      price=trek.price, payment="Unpaid", preference=preference, method=method, amount_paid=0, refunded=0,
                      participants=[Participant(name=name, age=int(age))
                                    for name, age in zip(names, ages)])
    total = f"₹{booking.total:,}" if booking.total is not None else "Price on request"
    db.session.add(booking)
    db.session.commit()
    flash(f"Confirmed for {count} participant{'s' if count != 1 else ''} · {total} total. Pay offline.", "success")
    return redirect(url_for("booking_history"))


@user_required
def cancel_booking(id):
    if len(request.form.get("reason","").strip())>500:
        from flask import abort
        abort(400)
    future = db.select(Trek.id).where(Trek.start_date > today(), Trek.status != "Completed")
    changed = Booking.query.filter(Booking.id == id, Booking.user_id == current_user.id,
                                   Booking.status == "Booked", Booking.trek_id.in_(future)).update(
        {Booking.status: "Cancelled", Booking.cancellation_reason: request.form.get("reason","").strip()[:500] or None}, synchronize_session=False)
    if changed:
        booking = db.session.get(Booking, id)
        Trek.query.filter_by(id=booking.trek_id).update({Trek.slots: Trek.slots + booking.participant_count})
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