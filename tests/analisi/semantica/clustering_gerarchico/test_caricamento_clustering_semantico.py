"""Lettura degli embedding delle chiavi per il clustering, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per le letture (il vettore è JSON invece di
REAL[]); non prova la transazione READ ONLY specifica di PostgreSQL.
"""

from datetime import datetime, timezone

import numpy as np
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from analisi.semantica.clustering_gerarchico.caricamento import (
    EmbeddingNonCoerentiError,
    carica_embedding_chiavi,
)
from analisi.semantica.embedding.calcolo import costruisci_testo, impronta
from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Chiave, ChiaveAlimento, EmbeddingChiave


pytestmark = [pytest.mark.integration]

MODELLO, DIGEST = "finto:4b", "sha256:aaa"


def embedding(id_chiave, nome, descrizione, vettore, *, modello=MODELLO, digest=DIGEST, dimensione=None):
    testo = costruisci_testo(nome, descrizione)
    return EmbeddingChiave(
        id_chiave=id_chiave, modello=modello, digest_modello=digest,
        dimensione=dimensione or len(vettore), testo_embedding=testo,
        impronta=impronta(testo, modello, digest), embedding=list(vettore),
        creato_il=datetime(2026, 11, 24, tzinfo=timezone.utc),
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
            Chiave(id=4, nome="Limone", descrizione="Acido."),
        ])
        for codice, id_chiave in [("000001", 1), ("000002", 1), ("000003", 2), ("000004", 3)]:
            sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=codice, categoria="X"))
            sessione.add(ChiaveAlimento(codice_alimento=codice, id_chiave=id_chiave))
        sessione.add_all([
            embedding(1, "Mela", "Dolce.", [3.0, 4.0]),
            embedding(2, "Cicoria", "Amaro.", [0.0, 1.0]),
            embedding(4, "Limone", "Acido.", [1.0, 0.0]),
            embedding(1, "Mela", "Dolce.", [1.0, 0.0, 0.0], modello="altro:0.6b"),
        ])
        sessione.commit()
    yield motore
    motore.dispose()


def modifica(motore, funzione):
    with Session(motore) as sessione:
        funzione(sessione)
        sessione.commit()


def test_carica_vettori_normalizzati_e_ordinati_per_nome(motore):
    dati = carica_embedding_chiavi(motore, MODELLO)

    assert dati.chiavi["nome"].tolist() == ["Cicoria", "Limone", "Mela"]
    assert dati.chiavi["id_chiave"].tolist() == [2, 4, 1]
    assert dati.chiavi["numero_alimenti"].tolist() == [1, 0, 2]
    np.testing.assert_allclose(dati.vettori, [[0.0, 1.0], [1.0, 0.0], [0.6, 0.8]])
    assert dati.etichette == ["2", "4", "1"]
    assert dati.digest_modello == DIGEST
    assert dati.numero_chiavi_catalogo == 4


@pytest.mark.regression
def test_chiave_senza_descrizione_esclusa_con_motivo(motore):
    dati = carica_embedding_chiavi(motore, MODELLO)
    assert dati.escluse == [{
        "id_chiave": 3, "nome": "Dolce verde", "numero_alimenti": 1,
        "motivo": "senza_descrizione",
        "descrizione_motivo": "la chiave non ha descrizione e quindi nessun embedding",
    }]


def test_altro_modello_letto_separatamente(motore):
    dati = carica_embedding_chiavi(motore, "altro:0.6b")
    assert dati.chiavi["nome"].tolist() == ["Mela"]
    assert {v["nome"]: v["motivo"] for v in dati.escluse} == {
        "Cicoria": "descrizione_senza_embedding",
        "Dolce verde": "senza_descrizione",
        "Limone": "descrizione_senza_embedding",
    }


@pytest.mark.regression
def test_embedding_non_allineato_blocca(motore):
    """Una descrizione cambiata dopo l'import non deve produrre un clustering su testi vecchi."""
    modifica(motore, lambda s: setattr(s.get(Chiave, 2), "descrizione", "Molto amaro."))
    with pytest.raises(EmbeddingNonCoerentiError) as errore:
        carica_embedding_chiavi(motore, MODELLO)
    assert errore.value.problemi == [
        "chiave 'Cicoria' (id 2): embedding non allineato a nome e descrizione attuali"
    ]


def test_impronta_alterata_blocca(motore):
    modifica(motore, lambda s: setattr(s.get(EmbeddingChiave, (4, MODELLO)), "impronta", "0" * 64))
    with pytest.raises(EmbeddingNonCoerentiError, match="impronta"):
        carica_embedding_chiavi(motore, MODELLO)


def test_digest_e_dimensioni_incoerenti_bloccano(motore):
    def altera(sessione):
        riga = sessione.get(EmbeddingChiave, (4, MODELLO))
        sessione.delete(riga)
        sessione.flush()
        sessione.add(embedding(4, "Limone", "Acido.", [1.0, 0.0, 0.0], digest="sha256:bbb"))

    modifica(motore, altera)
    with pytest.raises(EmbeddingNonCoerentiError) as errore:
        carica_embedding_chiavi(motore, MODELLO)
    assert "digest diversi tra le righe: ['sha256:aaa', 'sha256:bbb']" in errore.value.problemi
    assert "dimensioni diverse tra le righe: [2, 3]" in errore.value.problemi


def test_vettore_nullo_blocca(motore):
    modifica(motore, lambda s: setattr(s.get(EmbeddingChiave, (4, MODELLO)), "embedding", [0.0, 0.0]))
    with pytest.raises(EmbeddingNonCoerentiError, match="vettore nullo"):
        carica_embedding_chiavi(motore, MODELLO)


def test_modello_senza_embedding_blocca(motore):
    with pytest.raises(EmbeddingNonCoerentiError, match="nessun embedding del modello 'inesistente'"):
        carica_embedding_chiavi(motore, "inesistente")
