"""Initial releases, atomic membership, revision history and geospatial indexes."""

from alembic import op

from earth.db import metadata, migrate

revision = "001_events"
down_revision = None


def upgrade():
    migrate(op.get_bind())


def downgrade():
    metadata.drop_all(op.get_bind())
