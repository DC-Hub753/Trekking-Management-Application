from alembic import op
import sqlalchemy as sa
revision = "0005"
down_revision = "0004"

def upgrade():
    for name,kind in [("base_location",sa.String(100)),("experience",sa.String(300)),
                      ("qualifications",sa.String(500)),("introduction",sa.Text()),
                      ("rejection_reason",sa.String(500))]:
        op.add_column("staff",sa.Column(name,kind))
    op.add_column("treks",sa.Column("approval",sa.String(12),nullable=False,server_default="Approved"))
    op.add_column("treks",sa.Column("review_reason",sa.String(500)))
    op.add_column("treks",sa.Column("needs_assignment",sa.Boolean(),nullable=False,server_default=sa.false()))
    op.add_column("bookings",sa.Column("cancellation_reason",sa.String(500)))
    op.add_column("bookings",sa.Column("refund_reason",sa.String(500)))
    op.create_table("assignment_history",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("trek_id",sa.Integer(),sa.ForeignKey("treks.id"),nullable=False),
        sa.Column("staff_id",sa.Integer(),sa.ForeignKey("staff.id"),nullable=False),
        sa.Column("started",sa.DateTime(),nullable=False),
        sa.Column("ended",sa.DateTime()))
    op.execute("INSERT INTO assignment_history (trek_id,staff_id,started) SELECT id,staff_id,CURRENT_TIMESTAMP FROM treks WHERE staff_id IS NOT NULL")

def downgrade():
    raise RuntimeError("Restore a verified backup to preserve review history.")
