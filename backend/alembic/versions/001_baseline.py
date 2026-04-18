"""baseline: schema is created at app startup (create_all).

After first successful deploy you may run: alembic stamp head

Revision ID: 001
Revises:
Create Date: 2026-04-16

"""

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
