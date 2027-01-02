from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


# ------------------ Admin ------------------

class Admin(UserMixin, db.Model):
    __tablename__ = "admins"
    __table_args__ = (
        db.UniqueConstraint("singleton", name="uq_admin_singleton"),
        db.CheckConstraint("singleton = 1", name="ck_admin_singleton"),
    )

    id = db.Column(db.Integer, primary_key=True)
    singleton = db.Column(db.Integer, nullable=False, default=1, server_default="1")
    credential_revision = db.Column(db.String(80))
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    def get_id(self):
        return f"admin-{self.id}"

# ------------------ Users ------------------

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    is_blacklisted = db.Column(db.Boolean, default=False)

    def get_id(self):
        return f"user-{self.id}"

# ------------------ Staff ------------------

class Staff(UserMixin, db.Model):
    __tablename__ = "staff"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))

    base_location = db.Column(db.String(100))
    experience = db.Column(db.String(300))
    qualifications = db.Column(db.String(500))
    introduction = db.Column(db.Text)
    rejection_reason = db.Column(db.String(500))
    rejected = db.Column(db.Boolean, default=False)
    approved = db.Column(db.Boolean, default=False)
    blacklisted = db.Column(db.Boolean, default=False)


    def get_id(self):
        return f"staff-{self.id}"   

# ------------------ Trek ------------------

class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    location = db.Column(db.String(100), nullable=False)

    difficulty = db.Column(db.String(20))

    approval = db.Column(db.String(12), nullable=False, default="Approved")
    review_reason = db.Column(db.String(500))
    needs_assignment = db.Column(db.Boolean, nullable=False, default=False)
    cover = db.Column(db.String(160))
    creator_id = db.Column(db.Integer)
    organizer = db.relationship("Staff", foreign_keys="Trek.staff_id")
    description = db.Column(db.Text)
    price = db.Column(db.Integer)

    duration = db.Column(db.Integer)

    slots = db.Column(db.Integer)

    start_date = db.Column(db.Date)

    end_date = db.Column(db.Date)

    status = db.Column(db.String(20), default="Open")

    staff_id = db.Column(db.Integer, db.ForeignKey("staff.id"))


# ------------------ Booking ------------------

class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"))

    cancellation_reason = db.Column(db.String(500))
    refund_reason = db.Column(db.String(500))
    preference = db.Column(db.String(12))
    method = db.Column(db.String(20))
    amount_paid = db.Column(db.Integer)
    refunded = db.Column(db.Integer)

    @property
    def initial_due(self):
        if self.total is None or self.preference is None:
            return None
        return (self.total + 4) // 5 if self.preference == "Advance" else self.total

    @property
    def outstanding(self):
        return None if self.total is None or self.amount_paid is None else max(0, self.total-self.amount_paid)

    price = db.Column(db.Integer)
    payment = db.Column(db.String(12))
    trek = db.relationship(Trek, lazy="joined")
    user = db.relationship(User, lazy="joined")

    participants = db.relationship("Participant", order_by="Participant.id", lazy="selectin")

    @property
    def participant_count(self):
        return len(self.participants) or 1

    @property
    def total(self):
        return None if self.price is None else self.price * self.participant_count

    booking_date = db.Column(db.Date)

    status = db.Column(db.String(20), default="Booked")


class Participant(db.Model):
    __tablename__ = "participants"
    __table_args__ = (db.CheckConstraint("age BETWEEN 1 AND 120", name="valid_age"),)

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)  # Unknown only for imported reservations.


class Wishlist(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), primary_key=True)


class AssignmentHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey("staff.id"), nullable=False)
    started = db.Column(db.DateTime, nullable=False)
    ended = db.Column(db.DateTime)
    trek = db.relationship(Trek)
    staff = db.relationship(Staff)
