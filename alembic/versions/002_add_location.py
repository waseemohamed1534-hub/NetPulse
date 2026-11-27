"""Add an optional device location."""

from alembic import op
import sqlalchemy as sa

revision = "002_add_location"
down_revision = "001_create_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("devices", sa.Column("location", sa.String(255), nullable=True))


def downgrade() -> None:
    op.drop_column("devices", "location")
