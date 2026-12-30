"""Track intentionally applied environment credentials without storing the password."""
from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"


def upgrade():
    op.add_column("admins", sa.Column("credential_revision", sa.String(80)))


def downgrade():
    raise RuntimeError("Restore a verified backup to retain credential revision state.")
