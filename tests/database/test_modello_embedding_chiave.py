"""Modello e migrazione della tabella embedding_chiave, su SQLite in memoria.

SQLite applica chiave esterna con CASCADE (PRAGMA foreign_keys), chiave
primaria e i CHECK generici; il tipo ``real[]`` e il CHECK sull'array esistono
solo su PostgreSQL e qui sono verificati compilando il DDL, non eseguendolo.
"""

import importlib.util
from datetime import datetime, timezone
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateTable

from app.core.database import Base
from app.models.alimenti import Chiave, EmbeddingChiave


pytestmark = pytest.mark.integration

VERSIONI = Path(__file__).resolve().parents[2] / "database" / "migrations" / "versions"
MIGRAZIONI = [
    VERSIONI / "d4c8a1f2b6e3_creazione_tabelle_chiave.py",
    VERSIONI / "e5f1b9c3a7d2_aggiunta_descrizione_chiave.py",
    VERSIONI / "f6a2c8d4e1b5_creazione_tabella_embedding_chiave.py",
]
IMPRONTA = "a" * 64
ORA = datetime(2026, 11, 24, tzinfo=timezone.utc)


def nuovo_motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(motore, "connect")
    def attiva_chiavi_esterne(connessione_dbapi, _):
        connessione_dbapi.execute("PRAGMA foreign_keys=ON")

    return motore


def embedding(**valori):
    base = {
        "id_chiave": 1, "modello": "m:4b", "digest_modello": "d", "dimensione": 3,
        "testo_embedding": "Alimento: Mela. Sapore: dolce.", "impronta": IMPRONTA,
        "embedding": [0.6, 0.8, 0.0], "creato_il": ORA,
    }
    return EmbeddingChiave(**{**base, **valori})


@pytest.fixture
def sessione():
    motore = nuovo_motore()
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add_all([Chiave(id=1, nome="Mela", descrizione="dolce."), Chiave(id=2, nome="Limone")])
        sessione.commit()
        yield sessione
    motore.dispose()


def test_vettore_salvato_e_riletto(sessione):
    sessione.add(embedding())
    sessione.commit()
    sessione.expire_all()

    riga = sessione.get(EmbeddingChiave, (1, "m:4b"))
    assert riga.embedding == [0.6, 0.8, 0.0]
    assert riga.chiave.nome == "Mela"
    assert [e.modello for e in sessione.get(Chiave, 1).embeddings] == ["m:4b"]


def test_piu_modelli_per_la_stessa_chiave(sessione):
    sessione.add_all([embedding(), embedding(modello="m:0.6b")])
    sessione.commit()
    assert len(sessione.get(Chiave, 1).embeddings) == 2


@pytest.mark.parametrize(
    "valori",
    [
        pytest.param({"id_chiave": 99}, id="chiave-inesistente"),
        pytest.param({"dimensione": 0}, id="dimensione-zero"),
        pytest.param({"impronta": "abc"}, id="impronta-corta"),
        pytest.param({"modello": ""}, id="modello-vuoto"),
        pytest.param({"testo_embedding": ""}, id="testo-vuoto"),
        pytest.param({"embedding": None}, id="vettore-mancante"),
    ],
)
def test_righe_non_valide_rifiutate(sessione, valori):
    sessione.add(embedding(**valori))
    with pytest.raises(IntegrityError):
        sessione.commit()


def test_stessa_chiave_e_modello_rifiutati(sessione):
    sessione.add(embedding())
    sessione.commit()
    sessione.expunge_all()
    sessione.add(embedding())
    with pytest.raises(IntegrityError):
        sessione.commit()


@pytest.mark.regression
def test_eliminare_la_chiave_elimina_i_suoi_embedding(sessione):
    """L'import delle chiavi elimina le chiavi non più usate: l'embedding non deve bloccarlo."""
    sessione.add_all([embedding(), embedding(modello="m:0.6b")])
    sessione.commit()

    sessione.delete(sessione.get(Chiave, 1))
    sessione.commit()

    assert sessione.query(EmbeddingChiave).count() == 0


def test_ddl_postgresql_con_array_e_vincolo_sul_vettore():
    ddl_pg = str(CreateTable(EmbeddingChiave.__table__).compile(dialect=postgresql.dialect()))
    assert "embedding REAL[] NOT NULL" in ddl_pg
    assert "ck_embedding_chiave_vettore" in ddl_pg
    assert "cardinality(embedding) = dimensione" in ddl_pg
    assert "ON DELETE CASCADE" in ddl_pg

    ddl_sqlite = str(CreateTable(EmbeddingChiave.__table__).compile(dialect=sqlite.dialect()))
    assert "ck_embedding_chiave_vettore" not in ddl_sqlite
    assert "embedding JSON NOT NULL" in ddl_sqlite


def carica_migrazione(percorso):
    specifica = importlib.util.spec_from_file_location(f"migrazione_{percorso.stem}", percorso)
    modulo = importlib.util.module_from_spec(specifica)
    specifica.loader.exec_module(modulo)
    return modulo


def test_migrazione_in_sequenza():
    migrazione = carica_migrazione(MIGRAZIONI[-1])
    assert (migrazione.revision, migrazione.down_revision) == ("f6a2c8d4e1b5", "e5f1b9c3a7d2")


def test_migrazione_crea_tabella_conforme_al_modello_e_la_rimuove():
    migrazioni = [carica_migrazione(p) for p in MIGRAZIONI]
    motore = nuovo_motore()
    Base.metadata.tables["anagrafica_alimenti"].create(motore)

    with motore.begin() as connessione:
        contesto = MigrationContext.configure(connessione)
        with Operations.context(contesto):
            for migrazione in migrazioni:
                migrazione.upgrade()

        differenze = [
            differenza for differenza in compare_metadata(contesto, Base.metadata)
            if "embedding_chiave" in repr(differenza)
        ]
        assert differenze == []
        chiavi_esterne = inspect(connessione).get_foreign_keys("embedding_chiave")
        assert [(fk["referred_table"], fk["options"].get("ondelete")) for fk in chiavi_esterne] == [
            ("chiave", "CASCADE")
        ]
        connessione.execute(text("INSERT INTO chiave (id, nome) VALUES (1, 'Mela')"))
        connessione.execute(text(
            "INSERT INTO embedding_chiave VALUES (1, 'm', 'd', 2, 't', :impronta, '[1.0, 0.0]', :ora)"
        ), {"impronta": IMPRONTA, "ora": ORA})

        with Operations.context(contesto):
            migrazioni[-1].downgrade()
        tabelle = set(inspect(connessione).get_table_names())
        assert "embedding_chiave" not in tabelle and "chiave" in tabelle
    motore.dispose()
