"""Creazione tabelle chiave e chiave_alimento.

``chiave`` è il catalogo delle chiavi (id interno, nome unico); ``chiave_alimento``
assegna una sola chiave a ogni alimento dell'anagrafica.

Revision ID: d4c8a1f2b6e3
Revises: b7d3e5a1c924
Create Date: 2026-11-24
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d4c8a1f2b6e3"
down_revision: Union[str, None] = "b7d3e5a1c924"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "chiave",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="chiave_pkey"),
        sa.UniqueConstraint("nome", name="uq_chiave_nome"),
        sa.CheckConstraint(
            "nome <> '' AND nome = TRIM(nome)",
            name="ck_chiave_nome_valido",
        ),
    )
    op.create_table(
        "chiave_alimento",
        sa.Column("codice_alimento", sa.String(length=6), nullable=False),
        sa.Column("id_chiave", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["codice_alimento"],
            ["anagrafica_alimenti.codice_alimento"],
            name="fk_chiave_alimento_codice_alimento",
        ),
        sa.ForeignKeyConstraint(
            ["id_chiave"],
            ["chiave.id"],
            name="fk_chiave_alimento_id_chiave",
        ),
        sa.PrimaryKeyConstraint("codice_alimento", name="chiave_alimento_pkey"),
    )
    op.create_index(
        "ix_chiave_alimento_id_chiave",
        "chiave_alimento",
        ["id_chiave"],
    )


def downgrade() -> None:
    op.drop_index("ix_chiave_alimento_id_chiave", table_name="chiave_alimento")
    op.drop_table("chiave_alimento")
    op.drop_table("chiave")
