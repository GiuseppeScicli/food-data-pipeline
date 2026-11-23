"""Modello e migrazione della tabella cottura_alimento, verificati su SQLite in memoria.

SQLite applica chiavi esterne (con PRAGMA foreign_keys) e vincoli CHECK, ma non
sostituisce una prova della migrazione su PostgreSQL.
"""

import importlib.util
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, CotturaAlimento


pytestmark = pytest.mark.integration

MIGRAZIONE = (
    Path(__file__).resolve().parents[2]
    / "database" / "migrations" / "versions"
    / "b7d3e5a1c924_creazione_tabella_cottura_alimento.py"
)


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
            Angrafica_alimenti(codice_alimento="000026", nome_alimento="Farro perlato, cotto, al vapore", categoria="Cereali"),
        ])
        sessione.commit()
        yield sessione
    motore.dispose()


def test_cotto_e_crudo_validi(sessione):
    sessione.add_all([
        CotturaAlimento(codice_alimento="000020", stato_cottura=False),
        CotturaAlimento(codice_alimento="000025", stato_cottura=True, codice_alimento_crudo="000020"),
        CotturaAlimento(codice_alimento="000026", stato_cottura=True, codice_alimento_crudo="000020"),
    ])
    sessione.commit()

    cotto = sessione.get(CotturaAlimento, "000025")
    assert cotto.alimento.nome_alimento == "Farro perlato, cotto"
    assert cotto.alimento_crudo.nome_alimento == "Farro perlato, crudo"
    assert sessione.get(Angrafica_alimenti, "000020").cottura.stato_cottura is False


@pytest.mark.parametrize(
    ("codice", "stato", "crudo"),
    [
        pytest.param("000025", True, None, id="cotto-senza-crudo"),
        pytest.param("000020", False, "000025", id="crudo-con-collegamento"),
        pytest.param("000025", True, "000025", id="collegato-a-se-stesso"),
        pytest.param("000025", True, "999999", id="crudo-inesistente"),
        pytest.param("999999", False, None, id="alimento-inesistente"),
        pytest.param("000020", None, None, id="stato-mancante"),
    ],
)
def test_righe_non_valide_rifiutate(sessione, codice, stato, crudo):
    sessione.add(CotturaAlimento(codice_alimento=codice, stato_cottura=stato, codice_alimento_crudo=crudo))

    with pytest.raises(IntegrityError):
        sessione.commit()


def test_un_solo_stato_per_alimento(sessione):
    sessione.add(CotturaAlimento(codice_alimento="000020", stato_cottura=False))
    sessione.commit()
    sessione.expunge_all()

    sessione.add(CotturaAlimento(codice_alimento="000020", stato_cottura=False))
    with pytest.raises(IntegrityError):
        sessione.commit()


def carica_migrazione():
    specifica = importlib.util.spec_from_file_location("migrazione_cottura", MIGRAZIONE)
    modulo = importlib.util.module_from_spec(specifica)
    specifica.loader.exec_module(modulo)
    return modulo


def test_migrazione_segue_la_revisione_precedente():
    migrazione = carica_migrazione()

    assert migrazione.revision == "b7d3e5a1c924"
    assert migrazione.down_revision == "9c4a2f0d7e61"


def test_migrazione_crea_tabella_conforme_al_modello_e_la_rimuove():
    migrazione = carica_migrazione()
    motore = nuovo_motore()
    Base.metadata.tables["anagrafica_alimenti"].create(motore)

    with motore.begin() as connessione:
        contesto = MigrationContext.configure(connessione)
        with Operations.context(contesto):
            migrazione.upgrade()

        differenze = [
            differenza for differenza in compare_metadata(contesto, Base.metadata)
            if "cottura_alimento" in repr(differenza)
        ]
        assert differenze == []
        indici = {indice["name"] for indice in inspect(connessione).get_indexes("cottura_alimento")}
        assert indici == {"ix_cottura_alimento_codice_alimento_crudo"}

        with Operations.context(contesto):
            migrazione.downgrade()
        assert "cottura_alimento" not in inspect(connessione).get_table_names()
    motore.dispose()
