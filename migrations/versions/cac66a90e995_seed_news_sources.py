
"""seed news sources

Revision ID: cac66a90e995
Revises: f95135d8e6b2
Create Date: 2026-12-28 10:48:27.220605

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "cac66a90e995"
down_revision: Union[str, Sequence[str], None] = "f95135d8e6b2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    news_sources = sa.table(
        "news_sources",
        sa.column("name", sa.String),
        sa.column("rss_url", sa.String),
        sa.column("is_active", sa.Boolean),
    )

    op.bulk_insert(
        news_sources,
        [
            {
                "name": "BBC",
                "rss_url": "https://feeds.bbci.co.uk/news/rss.xml",
                "is_active": True,
            },
            {
                "name": "Suspilne",
                "rss_url": "https://suspilne.media/rss/all.rss",
                "is_active": True,
            },
            {
                "name": "Ukrainska Pravda",
                "rss_url": "https://www.pravda.com.ua/rss/view_news/",
                "is_active": True,
            },
        ],
    )


def downgrade() -> None:
    op.execute(
        sa.text(
            """
            DELETE FROM news_sources
            WHERE rss_url IN (
                'https://feeds.bbci.co.uk/news/rss.xml',
                'https://suspilne.media/rss/all.rss',
                'https://www.pravda.com.ua/rss/view_news/'
            )
            """
        )
    )
