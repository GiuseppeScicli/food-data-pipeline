"""Verifica in sola lettura di embedding_chiave, su SQLite in memoria."""

from datetime import datetime, timezone

import numpy as np
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from analisi.semantica.embedding.calcolo import costruisci_testo, impronta
from app.core.database import Base
from app.models.alimenti import Chiave, EmbeddingChiave
from database.checks.verifica_embedding_chiavi import verifica_embedding


pytestmark = pytest.mark.integration

MODELLO, DIGEST = "finto:4b", "sha256:aaa"


def riga(id_chiave, nome, descrizione, *, modello=MODELLO, digest=DIGEST, vettore=(0.6, 0.8), dimensione=2):
    testo = costruisci_testo(nome, descrizione)
    return EmbeddingChiave(
        id_chiave=id_chiave, modello=modello, digest_modello=digest, dimensione=dimensione,
        testo_embedding=testo, impronta=impronta(testo, modello, digest),
        embedding=list(vettore), creato_il=datetime(2026, 11, 24, tzinfo=timezone.utc),
    )


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(motore, "connect")
    def attiva_chiavi_esterne(connessione_dbapi, _):
        connessione_dbapi.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add_all([
            Chiave(id=1, nome="Mela", descrizione="Dolce."),
            Chiave(id=2, nome="Cicoria", descrizione="Amaro."),
            Chiave(id=3, nome="Dolce verde"),
        ])
        sessione.commit()
    yield motore
    motore.dispose()


def aggiungi(motore, *righe):
    with Session(motore) as sessione:
        sessione.add_all(righe)
        sessione.commit()


def test_tabella_coerente_superata(motore):
    aggiungi(motore, riga(1, "Mela", "Dolce."), riga(2, "Cicoria", "Amaro."))
    riepilogo = verifica_embedding(motore)
    assert riepilogo["esito"] == "superato", riepilogo["problemi"]
    assert riepilogo["chiavi_senza_descrizione"] == ["Dolce verde"]
    assert riepilogo["modelli"][MODELLO]["righe"] == 2


def test_tabella_vuota_fallisce(motore):
    riepilogo = verifica_embedding(motore)
    assert riepilogo["problemi"] == ["nessun embedding nella tabella"]


def test_chiave_con_descrizione_senza_embedding(motore):
    aggiungi(motore, riga(1, "Mela", "Dolce."))
    assert verifica_embedding(motore)["problemi"] == [
        f"[{MODELLO}] chiave 'Cicoria': descrizione senza embedding"
    ]


@pytest.mark.regression
def test_descrizione_modificata_dopo_l_import_segnalata(motore):
    aggiungi(motore, riga(1, "Mela", "Dolce."), riga(2, "Cicoria", "Amaro."))
    with Session(motore) as sessione:
        sessione.get(Chiave, 2).descrizione = "Molto amaro."
        sessione.commit()
    assert verifica_embedding(motore)["problemi"] == [
        f"[{MODELLO}] chiave 'Cicoria' (id 2): non allineato a nome e descrizione attuali, rigenerare"
    ]


@pytest.mark.parametrize(
    ("opzioni", "frammento"),
    [
        pytest.param({"vettore": (1.0, 1.0)}, "norma diversa da 1", id="norma"),
        pytest.param({"vettore": (1.0, 0.0, 0.0)}, "lunghezza 3", id="lunghezza"),
        pytest.param({"vettore": (float("nan"), 1.0)}, "non finiti", id="nan"),
    ],
)
def test_vettori_non_validi(motore, opzioni, frammento):
    aggiungi(motore, riga(1, "Mela", "Dolce.", **opzioni), riga(2, "Cicoria", "Amaro."))
    assert any(frammento in p for p in verifica_embedding(motore)["problemi"])


def test_impronta_alterata(motore):
    alterata = riga(1, "Mela", "Dolce.")
    alterata.impronta = "0" * 64
    aggiungi(motore, alterata, riga(2, "Cicoria", "Amaro."))
    assert any("impronta diversa" in p for p in verifica_embedding(motore)["problemi"])


def test_digest_e_dimensioni_incoerenti_nello_stesso_modello(motore):
    terzo = (1 / np.sqrt(3),) * 3
    aggiungi(
        motore,
        riga(1, "Mela", "Dolce."),
        riga(2, "Cicoria", "Amaro.", digest="sha256:bbb", vettore=terzo, dimensione=3),
    )
    problemi = verifica_embedding(motore)["problemi"]
    assert f"[{MODELLO}] dimensioni diverse tra le righe: [2, 3]" in problemi
    assert f"[{MODELLO}] digest diversi tra le righe: ['sha256:aaa', 'sha256:bbb']" in problemi


def test_filtro_per_modello(motore):
    aggiungi(motore, riga(1, "Mela", "Dolce."), riga(2, "Cicoria", "Amaro."),
             riga(1, "Mela", "Dolce.", modello="altro:0.6b"))
    assert verifica_embedding(motore, modello=MODELLO)["esito"] == "superato"
    assert verifica_embedding(motore, modello="altro:0.6b")["problemi"] == [
        "[altro:0.6b] chiave 'Cicoria': descrizione senza embedding"
    ]
