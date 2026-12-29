from alembic import op
import sqlalchemy as sa
revision = "0004"
down_revision = "0003"
def upgrade():
    op.add_column("treks", sa.Column("cover", sa.String(160)))
    op.add_column("treks", sa.Column("creator_id", sa.Integer()))
    op.add_column("staff", sa.Column("rejected", sa.Boolean(), server_default=sa.false()))
    for name, kind in [("preference",sa.String(12)),("method",sa.String(20)),("amount_paid",sa.Integer()),("refunded",sa.Integer())]:
        op.add_column("bookings",sa.Column(name,kind))
def downgrade():
    raise RuntimeError("Restore a verified backup.")
