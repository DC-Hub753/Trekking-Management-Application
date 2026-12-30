"""Enforce one administrator while preserving the existing account identifier."""
from alembic import op
import sqlalchemy as sa

revision = "0006"
down_revision = "0005"


def upgrade():
    if op.get_bind().execute(sa.text("SELECT COUNT(*) FROM admins")).scalar() > 1:
        raise RuntimeError("Multiple administrators found. No administrator records were removed. Review a backup before proceeding.")
    with op.batch_alter_table("admins") as batch:
        batch.add_column(sa.Column("singleton", sa.Integer(), nullable=False, server_default="1"))
        batch.create_unique_constraint("uq_admin_singleton", ["singleton"])
        batch.create_check_constraint("ck_admin_singleton", "singleton = 1")


def downgrade():
    raise RuntimeError("Restore a verified backup to preserve administrator protections.")
