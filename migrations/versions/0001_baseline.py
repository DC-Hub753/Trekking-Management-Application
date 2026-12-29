"""baseline

Revision ID: 0001
Revises:
Create Date: 2026-12-29 18:21:55.146763

"""
from alembic import op
from alembic.autogenerate import compare_metadata
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Freeze the original schema here, independent of future ORM changes.
    schema = sa.MetaData()
    sa.Table('admins', schema,
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('password', sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username')
    )
    sa.Table('staff', schema,
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=120), nullable=False),
        sa.Column('password', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('approved', sa.Boolean(), nullable=True),
        sa.Column('blacklisted', sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    sa.Table('users', schema,
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=120), nullable=False),
        sa.Column('password', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('is_blacklisted', sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    sa.Table('treks', schema,
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('location', sa.String(length=100), nullable=False),
        sa.Column('difficulty', sa.String(length=20), nullable=True),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.Column('slots', sa.Integer(), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('staff_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['staff_id'], ['staff.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    sa.Table('bookings', schema,
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('trek_id', sa.Integer(), nullable=True),
        sa.Column('booking_date', sa.Date(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.ForeignKeyConstraint(['trek_id'], ['treks.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    connection = op.get_bind()
    inspector = sa.inspect(connection)
    tables = set(inspector.get_table_names()) - {'alembic_version'}
    if not tables:
        schema.create_all(connection)
        return

    if (tables != set(schema.tables)
            or any(inspector.get_pk_constraint(t)['constrained_columns'] != ['id'] for t in tables)
            or compare_metadata(op.get_context(), schema)):
        raise RuntimeError("Unexpected legacy schema. Review a backup before migrating.")


def downgrade():
    raise RuntimeError("The baseline contains application records. Restore a verified backup instead.")
