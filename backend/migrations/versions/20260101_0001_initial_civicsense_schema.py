"""Initial LetsFixUP AI schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-01-01 00:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
        op.execute('CREATE EXTENSION IF NOT EXISTS "postgis"')
    from app.db.base import Base
    Base.metadata.create_all(bind=bind)

def downgrade() -> None:
    from app.db.base import Base
    Base.metadata.drop_all(bind=op.get_bind())
