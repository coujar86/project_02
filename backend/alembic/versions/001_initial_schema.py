"""initial_schema

Revision ID: 001_initial
Revises:
Create Date: 2025-02-23

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from app.db.models import (
    Base,
    User,
    Topic,
    Vote,
    Comment,
    Reply,
    TopicLike,
    CommentLike,
    ReplyLike,
    Payment,
)

# revision identifiers, used by Alembic.
revision: str = "001_initial"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all tables from ORM metadata."""
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    """Drop all tables."""
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
