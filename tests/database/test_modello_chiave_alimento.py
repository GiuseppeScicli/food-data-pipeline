"""Modelli e migrazione delle tabelle chiave e chiave_alimento, su SQLite in memoria.

SQLite applica chiavi esterne (con PRAGMA foreign_keys), UNIQUE e CHECK, ma non
sostituisce una prova della migrazione su PostgreSQL.
"""

import importlib.util
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Chiave, ChiaveAlimento


pytestmark = pytest.mark.integration

VERSIONI = Path(__file__).resolve().parents[2] / "database" / "migrations" / "versions"
MIGRAZIONE = VERSIONI / "d4c8a1f2b6e3_creazione_tabelle_chiave.py"
MIGRAZIONE_DESCRIZIONE = VERSIONI / "e5f1b9c3a7d2_aggiunta_descrizione_chiave.py"
# embedding_chiave dipende da chiave: la sua migrazione è verificata in test_modello_embedding_chiave.py
MIGRAZIONE_EMBEDDING = VERSIONI / "f6a2c8d4e1b5_creazione_tabella_embedding_chiave.py"


def nuovo_motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(motore, "connect")
    def attiva_chiavi_esterne(connessione_dbapi, _):
        connessione_dbapi.execute("PRAGMA foreign_keys=ON")

    return motore


@pytest.fixture
def sessione():
    motore = nuovo_motore()
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add_all([
            Angrafica_alimenti(codice_alimento="000020", nome_alimento="Farro perlato, crudo", categoria="Cereali"),
            Angrafica_alimenti(codice_alimento="000025", nome_alimento="Farro perlato, cotto", categoria="Cereali"),
            Angrafica_alimenti(codice_alimento="002000", nome_alimento="Limoni", categoria="Frutta"),
            Chiave(id=1, nome="Farro", descrizione="Cereale antico"),
            Chiave(id=2, nome="Agrumi"),
        ])
        sessione.commit()
        yield sessione
    motore.dispose()


def test_chiave_condivisa_tra_alimenti(sessione):
    sessione.add_all([
        ChiaveAlimento(codice_alimento="000020", id_chiave=1),
        ChiaveAlimento(codice_alimento="000025", id_chiave=1),
        ChiaveAlimento(codice_alimento="002000", id_chiave=2),
    ])
    sessione.commit()

    farro = sessione.get(Chiave, 1)
    assert farro.descrizione == "Cereale antico"
    assert sessione.get(Chiave, 2).descrizione is None
    assert sorted(a.codice_alimento for a in farro.alimenti) == ["000020", "000025"]
    assert sessione.get(Angrafica_alimenti, "002000").chiave.chiave.nome == "Agrumi"
    assert sessione.get(ChiaveAlimento, "000020").alimento.nome_alimento == "Farro perlato, crudo"


@pytest.mark.parametrize(
    ("codice", "id_chiave"),
    [
        pytest.param("999999", 1, id="alimento-inesistente"),
        pytest.param("000020", 99, id="chiave-inesistente"),
        pytest.param("000020", None, id="chiave-mancante"),
    ],
)
def test_assegnazioni_non_valide_rifiutate(sessione, codice, id_chiave):
    sessione.add(ChiaveAlimento(codice_alimento=codice, id_chiave=id_chiave))

    with pytest.raises(IntegrityError):
        sessione.commit()


def test_una_sola_chiave_per_alimento(sessione):
    sessione.add(ChiaveAlimento(codice_alimento="000020", id_chiave=1))
    sessione.commit()
    sessione.expunge_all()

    sessione.add(ChiaveAlimento(codice_alimento="000020", id_chiave=2))
    with pytest.raises(IntegrityError):
        sessione.commit()


@pytest.mark.parametrize(
    "nome",
    [
        pytest.param("Farro", id="duplicato"),
        pytest.param("", id="vuoto"),
        pytest.param(" Riso", id="spazio-iniziale"),
        pytest.param("Riso ", id="spazio-finale"),
        pytest.param(None, id="mancante"),
    ],
)
def test_nomi_chiave_non_validi_rifiutati(sessione, nome):
    sessione.add(Chiave(nome=nome))

    with pytest.raises(IntegrityError):
        sessione.commit()


def test_chiave_usata_non_eliminabile(sessione):
    sessione.add(ChiaveAlimento(codice_alimento="000020", id_chiave=1))
    sessione.commit()

    sessione.delete(sessione.get(Chiave, 1))
    with pytest.raises(IntegrityError):
        sessione.commit()


def test_eliminare_un_alimento_elimina_la_sua_assegnazione(sessione):
    sessione.add(ChiaveAlimento(codice_alimento="000020", id_chiave=1))
    sessione.commit()

    sessione.delete(sessione.get(Angrafica_alimenti, "000020"))
    sessione.commit()

    assert sessione.get(ChiaveAlimento, "000020") is None
    assert sessione.get(Chiave, 1) is not None


def carica_migrazione(percorso=MIGRAZIONE):
    specifica = importlib.util.spec_from_file_location(f"migrazione_{percorso.stem}", percorso)
    modulo = importlib.util.module_from_spec(specifica)
    specifica.loader.exec_module(modulo)
    return modulo


def test_migrazioni_in_sequenza():
    tabelle = carica_migrazione()
    descrizione = carica_migrazione(MIGRAZIONE_DESCRIZIONE)

    assert (tabelle.revision, tabelle.down_revision) == ("d4c8a1f2b6e3", "b7d3e5a1c924")
    assert (descrizione.revision, descrizione.down_revision) == ("e5f1b9c3a7d2", "d4c8a1f2b6e3")


def test_migrazione_descrizione_aggiunge_e_rimuove_la_colonna():
    tabelle = carica_migrazione()
    descrizione = carica_migrazione(MIGRAZIONE_DESCRIZIONE)
    motore = nuovo_motore()
    Base.metadata.tables["anagrafica_alimenti"].create(motore)

    with motore.begin() as connessione:
        contesto = MigrationContext.configure(connessione)
        with Operations.context(contesto):
            tabelle.upgrade()
            connessione.execute(text("INSERT INTO chiave (id, nome) VALUES (1, 'Farro')"))
            descrizione.upgrade()
        colonne = {c["name"]: c for c in inspect(connessione).get_columns("chiave")}
        assert colonne["descrizione"]["nullable"] is True
        assert connessione.execute(text("SELECT nome, descrizione FROM chiave")).all() == [("Farro", None)]

        with Operations.context(contesto):
            descrizione.downgrade()
        assert "descrizione" not in {c["name"] for c in inspect(connessione).get_columns("chiave")}
        assert connessione.execute(text("SELECT nome FROM chiave")).scalars().all() == ["Farro"]
    motore.dispose()


def test_migrazioni_creano_tabelle_conformi_al_modello_e_le_rimuovono():
    migrazione = carica_migrazione()
    descrizione = carica_migrazione(MIGRAZIONE_DESCRIZIONE)
    embedding = carica_migrazione(MIGRAZIONE_EMBEDDING)
    motore = nuovo_motore()
    Base.metadata.tables["anagrafica_alimenti"].create(motore)

    with motore.begin() as connessione:
        contesto = MigrationContext.configure(connessione)
        with Operations.context(contesto):
            migrazione.upgrade()
            descrizione.upgrade()
            embedding.upgrade()

        differenze = [
            differenza for differenza in compare_metadata(contesto, Base.metadata)
            if "chiave" in repr(differenza)
        ]
        assert differenze == []
        ispettore = inspect(connessione)
        indici = {indice["name"] for indice in ispettore.get_indexes("chiave_alimento")}
        assert indici == {"ix_chiave_alimento_id_chiave"}
        unici = {vincolo["name"] for vincolo in ispettore.get_unique_constraints("chiave")}
        assert unici == {"uq_chiave_nome"}

        with Operations.context(contesto):
            embedding.downgrade()
            descrizione.downgrade()
            migrazione.downgrade()
        tabelle = set(inspect(connessione).get_table_names())
        assert {"chiave", "chiave_alimento", "embedding_chiave"}.isdisjoint(tabelle)
    motore.dispose()
