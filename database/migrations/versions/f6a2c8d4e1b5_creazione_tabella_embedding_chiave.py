"""Creazione della tabella embedding_chiave.

Un embedding per chiave e modello, calcolato su nome e descrizione del sapore.
Il vettore è ``real[]``; i vincoli sull'array esistono solo su PostgreSQL. La
riga viene eliminata con la sua chiave (ON DELETE CASCADE): è un dato derivato.

Revision ID: f6a2c8d4e1b5
Revises: e5f1b9c3a7d2
Create Date: 2026-11-24
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "f6a2c8d4e1b5"
down_revision: Union[str, None] = "e5f1b9c3a7d2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "embedding_chiave",
        sa.Column("id_chiave", sa.Integer(), nullable=False),
        sa.Column("modello", sa.String(), nullable=False),
        sa.Column("digest_modello", sa.String(), nullable=False),
        sa.Column("dimensione", sa.Integer(), nullable=False),
        sa.Column("testo_embedding", sa.String(), nullable=False),
        sa.Column("impronta", sa.String(length=64), nullable=False),
        sa.Column(
            "embedding",
            postgresql.ARRAY(sa.REAL()).with_variant(sa.JSON(), "sqlite"),
            nullable=False,
        ),
        sa.Column("creato_il", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["id_chiave"],
            ["chiave.id"],
            name="fk_embedding_chiave_id_chiave",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id_chiave", "modello", name="embedding_chiave_pkey"),
        sa.CheckConstraint("dimensione > 0", name="ck_embedding_chiave_dimensione_positiva"),
        sa.CheckConstraint(
            "modello <> '' AND digest_modello <> '' AND testo_embedding <> ''",
            name="ck_embedding_chiave_testi_non_vuoti",
        ),
        sa.CheckConstraint("length(impronta) = 64", name="ck_embedding_chiave_impronta"),
    )
    if op.get_bind().dialect.name == "postgresql":
        op.create_check_constraint(
            "ck_embedding_chiave_vettore",
            "embedding_chiave",
            "array_ndims(embedding) = 1 AND cardinality(embedding) = dimensione "
            "AND array_position(embedding, NULL) IS NULL",
        )


def downgrade() -> None:
    op.drop_table("embedding_chiave")
