"""Add one roster per reservation without rewriting legacy bookings."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"


def upgrade():
    op.create_table(
        "participants",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("booking_id", sa.Integer(), sa.ForeignKey("bookings.id"), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("age", sa.Integer()),
        sa.CheckConstraint("age BETWEEN 1 AND 120", name="valid_age"),
    )
    op.create_index("ix_participants_booking_id", "participants", ["booking_id"])
    op.execute("""
        INSERT INTO participants (booking_id, name)
        SELECT b.id, COALESCE(u.name, 'Archived account')
        FROM bookings AS b LEFT JOIN users AS u ON u.id = b.user_id
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup to preserve participant records.")
