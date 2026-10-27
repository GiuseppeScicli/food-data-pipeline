"""Aggiunta risultati testuali, limiti e valori per porzione.

Revision ID: 9c4a2f0d7e61
Revises: 1621b75ff1ec
Create Date: 2026-10-27
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9c4a2f0d7e61"
down_revision: Union[str, None] = "1621b75ff1ec"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABELLE_VALORI = (
    "valore_altro",
    "valore_aminoacido",
    "valore_grasso",
    "valore_macronutriente",
    "valore_minerale",
    "valore_vitamina",
    "valore_zucchero",
)


def upgrade() -> None:
    for tabella in TABELLE_VALORI:
        op.add_column(tabella, sa.Column("valore_testuale", sa.String(), nullable=True))
        op.add_column(tabella, sa.Column("min", sa.Float(), nullable=True))
        op.add_column(tabella, sa.Column("max", sa.Float(), nullable=True))
        op.add_column(tabella, sa.Column("valore_porzione", sa.Float(), nullable=True))
        op.add_column(
            tabella,
            sa.Column("valore_porzione_testuale", sa.String(), nullable=True),
        )


def downgrade() -> None:
    for tabella in reversed(TABELLE_VALORI):
        op.drop_column(tabella, "valore_porzione_testuale")
        op.drop_column(tabella, "valore_porzione")
        op.drop_column(tabella, "max")
        op.drop_column(tabella, "min")
        op.drop_column(tabella, "valore_testuale")
