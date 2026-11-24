"""Lettura delle chiavi da embeddare, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per la query di lettura; non prova la
transazione READ ONLY specifica di PostgreSQL.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Chiave, ChiaveAlimento
from analisi.semantica.embedding.caricamento import carica_chiavi, motivo_esclusione


@pytest.fixture
def motore():
    motore = create_engine("sqlite://")
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        chiavi = [
            Chiave(id=1, nome="Mela", descrizione="Al palato il gusto è dolce."),
            Chiave(id=2, nome="Dolce verde", descrizione=None),
            Chiave(id=3, nome="Patè", descrizione="Al palato il gusto è umami."),
            Chiave(id=4, nome="Vuota", descrizione="   "),
            Chiave(id=5, nome="Orfana", descrizione="Al naso note erbacee."),
        ]
        sessione.add_all(chiavi)
        for codice, id_chiave in [("000001", 1), ("000002", 1), ("000003", 2), ("000004", 3)]:
            sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=codice, categoria="X"))
            sessione.add(ChiaveAlimento(codice_alimento=codice, id_chiave=id_chiave))
        sessione.commit()
    yield motore
    motore.dispose()


@pytest.mark.integration
def test_carica_separa_valide_ed_escluse(motore):
    dati = carica_chiavi(motore)

    assert dati.numero_chiavi_database == 5
    assert dati.valide["nome"].tolist() == ["Mela", "Orfana", "Patè"]
    assert dict(zip(dati.valide["nome"], dati.valide["numero_alimenti"])) == {
        "Mela": 2, "Orfana": 0, "Patè": 1,
    }
    assert {(v["nome"], v["motivo"]) for v in dati.escluse} == {
        ("Dolce verde", "descrizione_assente"),
        ("Vuota", "descrizione_assente"),
    }
    assert dati.numero_alimenti_esclusi == 1


@pytest.mark.integration
@pytest.mark.regression
def test_chiave_senza_descrizione_esclusa_e_non_embeddata(motore):
    """Regressione: "Dolce verde" (descrizione NULL) non deve finire tra le chiavi da embeddare."""
    dati = carica_chiavi(motore)
    assert "Dolce verde" not in dati.valide["nome"].tolist()
    voce = next(v for v in dati.escluse if v["nome"] == "Dolce verde")
    assert voce == {
        "id_chiave": 2,
        "nome": "Dolce verde",
        "numero_alimenti": 1,
        "motivo": "descrizione_assente",
        "descrizione_motivo": "la chiave non ha una descrizione del sapore",
    }


@pytest.mark.unit
@pytest.mark.parametrize(
    ("nome", "descrizione", "atteso"),
    [
        ("Mela", "Dolce.", None),
        ("", "Dolce.", "nome_non_valido"),
        ("Mela", None, "descrizione_assente"),
        ("Mela", " Dolce.", "spazi_ai_bordi"),
        ("Mela ", "Dolce.", "spazi_ai_bordi"),
        ("Pat�", "Dolce.", "carattere_non_valido"),
    ],
)
def test_motivo_esclusione(nome, descrizione, atteso):
    assert motivo_esclusione(nome, descrizione) == atteso
