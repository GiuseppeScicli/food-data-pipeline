"""Aggiunta della colonna descrizione alla tabella chiave.

Una descrizione facoltativa per ogni chiave.

Revision ID: e5f1b9c3a7d2
Revises: d4c8a1f2b6e3
Create Date: 2026-11-24
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e5f1b9c3a7d2"
down_revision: Union[str, None] = "d4c8a1f2b6e3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("chiave", sa.Column("descrizione", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("chiave", "descrizione")
