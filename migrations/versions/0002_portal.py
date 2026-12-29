"""Individual reservations, offline payment records and private wishlists."""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.add_column("treks", sa.Column("description", sa.Text()))
    op.add_column("treks", sa.Column("price", sa.Integer()))
    op.add_column("bookings", sa.Column("price", sa.Integer()))
    op.add_column("bookings", sa.Column("payment", sa.String(12)))
    op.create_table("wishlist",
                    sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), primary_key=True),
                    sa.Column("trek_id", sa.Integer(), sa.ForeignKey("treks.id"), primary_key=True))


def downgrade():
    raise RuntimeError("Restore a verified backup to preserve payment and wishlist records.")
