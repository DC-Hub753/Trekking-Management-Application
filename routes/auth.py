from flask import render_template, request, redirect, url_for, flash
import re
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, Admin, User, Staff
from config import login_manager


# -----------------------------
# User Loader
# -----------------------------

@login_manager.user_loader
def load_user(user_id):

    try:
        role, id = user_id.split("-", 1)
        id = int(id)
        if not 0 < id < 2**63:
            return None
    except (ValueError, AttributeError):
        return None

    if role == "admin":
        return db.session.get(Admin, id)

    elif role == "user":
        return db.session.get(User, id)

    elif role == "staff":
        return db.session.get(Staff, id)

    return None


# -----------------------------
# User Registration
# -----------------------------

def account_fields(account=None,require_current=True):
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    password = request.form.get("password", "")
    if not 1 <= len(name) <= 100 or len(email) > 120 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter your name and a valid email address.")
    if not re.fullmatch(r"[0-9]{10}", phone):
        raise ValueError("Enter exactly 10 numeric digits for your phone number.")
    if require_current and account and account.email != email and not check_password_hash(
            account.password, request.form.get("current_password", "")):
        raise ValueError("Enter your current password to change email.")
    if not account or account.email.lower() != email:
        for model, field in [(User, User.email), (Staff, Staff.email), (Admin, Admin.username)]:
            if model.query.filter(db.func.lower(field) == email).first():
                raise ValueError("Email already registered.")
    fields = dict(name=name, email=email, phone=phone)
    if not account:
        fields["password"] = hash_new(password)
    return fields


COMMON_PASSWORDS = ("password", "password1234", "12345678", "123456789012", "qwertyuiop12")


def hash_new(password):
    if (len(password.strip()) < 8 or len(password) > 128
            or len(set(password)) < 4 or password.lower() in COMMON_PASSWORDS):
        raise ValueError("Use a less predictable password of 8 to 128 characters.")
    return generate_password_hash(password)


def professional_fields():
    data={key:request.form.get(key,"").strip() for key in
          ("base_location","experience","qualifications","introduction")}
    if not data["base_location"] or len(data["base_location"])>100:
        raise ValueError("Enter your base location (up to 100 characters).")
    if not data["experience"] or len(data["experience"])>300:
        raise ValueError("Describe your trekking experience (up to 300 characters).")
    if len(data["qualifications"])>500 or len(data["introduction"])>2000:
        raise ValueError("Shorten the professional details.")
    return data


def register(model):
    if request.method == "POST":
        try:
            fields=account_fields()
            if model is Staff:
                fields.update(professional_fields())
            db.session.add(model(**fields))
            db.session.commit()
            flash("Account created. Sign in." if model is User else "Application sent for approval.", "success")
            return redirect(url_for("login"))
        except (ValueError, IntegrityError) as error:
            db.session.rollback()
            flash(str(error) if isinstance(error, ValueError) else "Email already registered.", "danger")
    return render_template("register.html", staff=model is Staff)


def register_user():
    return register(User)


def register_staff():
    return register(Staff)


def profile():
    if request.method == "POST":
        try:
            fields=account_fields(current_user)
            if isinstance(current_user._get_current_object(),Staff):
                fields.update(professional_fields())
            for field, value in fields.items():
                setattr(current_user, field, value)
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(request.path)
        except (ValueError, IntegrityError) as error:
            db.session.rollback()
            flash(str(error) if isinstance(error, ValueError) else "Email already registered.", "danger")
    return render_template("profile.html")


@login_required
def password():
    if request.method == "POST":
        try:
            if not check_password_hash(current_user.password, request.form.get("current_password", "")):
                raise ValueError("Incorrect current password.")
            current_user.password = hash_new(request.form.get("password", ""))
            db.session.commit()
            logout_user()
            flash("Password changed. Please sign in again.", "success")
            return redirect(url_for("login"))
        except ValueError as error:
            flash(str(error), "danger")
    return render_template("password.html")


# -----------------------------
# Login
# -----------------------------

def login():

    if request.method == "POST":

        username = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        accounts = [
            (Admin.query.filter_by(username=username).first(), "admin_dashboard"),
            (User.query.filter(db.func.lower(User.email) == username.lower()).first(), "user_dashboard"),
            (Staff.query.filter(db.func.lower(Staff.email) == username.lower()).first(), "staff_dashboard"),
        ]
        for account, target in accounts:
            if not account or not check_password_hash(account.password, password):
                continue
            if getattr(account, "is_blacklisted", False) or getattr(account, "blacklisted", False):
                flash("Account unavailable. Contact the administrator.", "danger")
                return redirect(url_for("login"))
            if isinstance(account, Staff) and not account.approved:
                flash("Application rejected: "+(account.rejection_reason or "Contact the administrator.") if account.rejected else "Your application is awaiting approval.", "warning")
                return redirect(url_for("login"))
            login_user(account)
            return redirect(url_for(target))
        flash("Invalid credentials.", "danger")

    return render_template("login.html")


# -----------------------------
# Logout
# -----------------------------

def logout():

    logout_user()

    flash(
        "Logged Out Successfully",
        "success"
    )

    return redirect(url_for("login"))


# -----------------------------
# Route Registration
# -----------------------------

def register_auth_routes(app):
    app.add_url_rule("/password", "password", password, methods=["GET", "POST"])

    app.add_url_rule(
        "/register-user",
        "register_user",
        register_user,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/register-staff",
        "register_staff",
        register_staff,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/login",
        "login",
        login,
        methods=["GET", "POST"]
    )

    app.add_url_rule(
        "/logout",
        "logout",
        logout,
        methods=["POST"]
    )