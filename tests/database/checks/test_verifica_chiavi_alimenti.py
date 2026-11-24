"""Controllo in sola lettura delle tabelle chiave e chiave_alimento, su SQLite."""

import json

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Chiave, ChiaveAlimento
from database.checks.verifica_chiavi_alimenti import verifica_chiavi


pytestmark = pytest.mark.integration


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(motore, "connect")
    def attiva_chiavi_esterne(connessione_dbapi, _):
        connessione_dbapi.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add_all([
            Angrafica_alimenti(codice_alimento="000020", nome_alimento="Farro, crudo", categoria="C"),
            Angrafica_alimenti(codice_alimento="000025", nome_alimento="Farro, cotto", categoria="C"),
            Angrafica_alimenti(codice_alimento="002000", nome_alimento="Limoni", categoria="F"),
            Chiave(id=1, nome="Farro", descrizione="Cereale antico"),
            Chiave(id=2, nome="Agrumi"),
        ])
        sessione.flush()
        sessione.add_all([
            ChiaveAlimento(codice_alimento="000020", id_chiave=1),
            ChiaveAlimento(codice_alimento="000025", id_chiave=1),
            ChiaveAlimento(codice_alimento="002000", id_chiave=2),
        ])
        sessione.commit()
    yield motore
    motore.dispose()


def aggiungi(motore, *oggetti):
    with Session(motore) as sessione:
        sessione.add_all(oggetti)
        sessione.commit()


def test_dati_coerenti_con_json(motore, tmp_path):
    percorso = tmp_path / "conteggio.json"
    percorso.write_text(json.dumps({"Agrumi": 1, "Farro": 2}), encoding="utf-8")

    riepilogo = verifica_chiavi(motore, percorso)

    assert riepilogo["esito"] == "superato", riepilogo["problemi"]
    assert riepilogo["righe_chiave_alimento"] == 3
    assert riepilogo["chiavi_nel_catalogo"] == 2
    assert riepilogo["chiavi_senza_descrizione"] == 1
    assert riepilogo["confronto_json"] == "eseguito"


def test_json_assente_non_e_un_errore(motore, tmp_path):
    riepilogo = verifica_chiavi(motore, tmp_path / "assente.json")

    assert riepilogo["esito"] == "superato"
    assert riepilogo["confronto_json"].startswith("non_eseguito")


def test_conteggio_diverso_dal_json(motore, tmp_path):
    percorso = tmp_path / "conteggio.json"
    percorso.write_text(json.dumps({"Agrumi": 1, "Farro": 3}), encoding="utf-8")

    riepilogo = verifica_chiavi(motore, percorso)

    assert riepilogo["problemi"] == ["chiave 'Farro': JSON 3, database 2"]


def test_alimento_senza_chiave(motore):
    aggiungi(motore, Angrafica_alimenti(codice_alimento="003000", nome_alimento="Mele", categoria="F"))

    assert verifica_chiavi(motore, None)["problemi"] == ["003000: senza chiave"]


def test_chiave_senza_alimenti(motore):
    aggiungi(motore, Chiave(id=3, nome="Riso"))

    assert verifica_chiavi(motore, None)["problemi"] == ["chiave 'Riso' (id 3) senza alimenti"]


def test_chiavi_quasi_uguali(motore):
    with Session(motore) as sessione:
        sessione.add(Chiave(id=3, nome="farro"))
        sessione.flush()
        sessione.get(ChiaveAlimento, "000025").id_chiave = 3
        sessione.commit()

    problemi = verifica_chiavi(motore, None)["problemi"]

    assert problemi == ["chiavi che differiscono solo per maiuscole o spazi: 'Farro', 'farro'"]
