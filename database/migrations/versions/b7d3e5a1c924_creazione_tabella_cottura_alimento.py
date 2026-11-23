"""Creazione tabella cottura_alimento.

Una riga per alimento: stato di cottura e, se cotto, codice dell'alimento
crudo di riferimento.

Revision ID: b7d3e5a1c924
Revises: 9c4a2f0d7e61
Create Date: 2026-11-23
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b7d3e5a1c924"
down_revision: Union[str, None] = "9c4a2f0d7e61"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "cottura_alimento",
        sa.Column("codice_alimento", sa.String(length=6), nullable=False),
        sa.Column("stato_cottura", sa.Boolean(), nullable=False),
        sa.Column("codice_alimento_crudo", sa.String(length=6), nullable=True),
        sa.ForeignKeyConstraint(
            ["codice_alimento"],
            ["anagrafica_alimenti.codice_alimento"],
            name="fk_cottura_alimento_codice_alimento",
        ),
        sa.ForeignKeyConstraint(
            ["codice_alimento_crudo"],
            ["anagrafica_alimenti.codice_alimento"],
            name="fk_cottura_alimento_codice_alimento_crudo",
        ),
        sa.PrimaryKeyConstraint("codice_alimento", name="cottura_alimento_pkey"),
        sa.CheckConstraint(
            "(stato_cottura AND codice_alimento_crudo IS NOT NULL) "
            "OR (NOT stato_cottura AND codice_alimento_crudo IS NULL)",
            name="ck_cottura_alimento_crudo_coerente",
        ),
        sa.CheckConstraint(
            "codice_alimento_crudo <> codice_alimento",
            name="ck_cottura_alimento_crudo_diverso",
        ),
    )
    op.create_index(
        "ix_cottura_alimento_codice_alimento_crudo",
        "cottura_alimento",
        ["codice_alimento_crudo"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_cottura_alimento_codice_alimento_crudo",
        table_name="cottura_alimento",
    )
    op.drop_table("cottura_alimento")
