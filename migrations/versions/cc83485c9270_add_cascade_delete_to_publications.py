"""Add cascade delete to publications

Revision ID: cc83485c9270
Revises: 4db043d63f1a
Create Date: 2026-12-26 09:32:02.558901

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'cc83485c9270'
down_revision: Union[str, Sequence[str], None] = '4db043d63f1a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "publications_news_id_fkey",
        "publications",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "fk_publications_news_id_news",
        "publications",
        "news",
        ["news_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_publications_news_id_news",
        "publications",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "publications_news_id_fkey",
        "publications",
        "news",
        ["news_id"],
        ["id"],
    )
