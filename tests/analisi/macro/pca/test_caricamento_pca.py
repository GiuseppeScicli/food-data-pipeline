"""Lettura dei nutrienti per la PCA, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per le query di lettura usate qui; non prova
il comportamento specifico di PostgreSQL (es. la transazione READ ONLY).
"""

import math

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import (
    Angrafica_alimenti,
    Corponutriente,
    CotturaAlimento,
    Macronutriente,
    Tecnica,
    Valore_macronutriente,
)
from analisi.macro.pca.caricamento import (
    NUTRIENTI_PCA,
    VALORE_TRACCE,
    DatiNonCoerentiError,
    carica_dati_pca,
)


pytestmark = [pytest.mark.integration]

FIBRA = "Fibra totale (g)"
CATALOGO = [*NUTRIENTI_PCA, "Acqua (g)"]
COMPLETI = {
    "Proteine (g)": 10.0,
    "Lipidi (g)": 2.0,
    "Carboidrati disponibili (g)": 60.0,
    "Alcool (g)": 0.0,
    FIBRA: 3.0,
    "Acqua (g)": 20.0,
}


def _senza(nutriente):
    return {k: v for k, v in COMPLETI.items() if k != nutriente}


def _alimento(sessione, codice, nome, *, cotto=False, crudo=None, valori=COMPLETI,
              cottura=True, categoria="Cereali"):
    sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=nome, categoria=categoria))
    corpo = Corponutriente(codice_alimento=codice)
    sessione.add(corpo)
    sessione.flush()
    if cottura:
        sessione.add(CotturaAlimento(
            codice_alimento=codice, stato_cottura=cotto, codice_alimento_crudo=crudo,
        ))
    for nutriente, valore in valori.items():
        numero, testo = (None, valore) if isinstance(valore, str) else (valore, None)
        sessione.add(Valore_macronutriente(
            id_corponutriente=corpo.id, id_macronutriente=sessione.ids[nutriente],
            id_tecnica=1, valore=numero, valore_testuale=testo,
        ))


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add(Tecnica(id=1, tipo_tecnica="Analitica"))
        sessione.add_all(
            Macronutriente(id=i, nome_macronutriente=n, unita_di_misura="g")
            for i, n in enumerate(CATALOGO, start=1)
        )
        sessione.flush()
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}

        _alimento(sessione, "000001", "Riso, crudo")
        _alimento(sessione, "000002", "Riso, cotto", cotto=True, crudo="000001")
        _alimento(sessione, "000003", "Vino", categoria="Bevande alcoliche",
                  valori={**COMPLETI, "Alcool (g)": 9.5})
        _alimento(sessione, "000004", "Cacao", categoria="Prodotti vari", valori=_senza(FIBRA))
        _alimento(sessione, "000005", "Crema", categoria="Dolci", valori={**COMPLETI, FIBRA: "-"})
        _alimento(sessione, "000006", "Olio", valori={**COMPLETI, FIBRA: "tr", "Proteine (g)": "tr"})
        _alimento(sessione, "000007", "Spezia", valori={**COMPLETI, "Lipidi (g)": "-"})
        _alimento(sessione, "000008", "Errato", valori={**COMPLETI, FIBRA: -1.0})
        _alimento(sessione, "000009", "Tè", valori=_senza("Carboidrati disponibili (g)"))
        sessione.commit()
    yield motore
    motore.dispose()


def test_matrice_con_tutti_i_non_cotti_utilizzabili(motore):
    dati = carica_dati_pca(motore)
    assert dati.valori["codice_alimento"].tolist() == ["000001", "000003", "000004", "000005", "000006"]
    assert list(dati.valori.columns) == [
        "codice_alimento", "nome_alimento", "categoria", *NUTRIENTI_PCA,
    ]
    assert dati.nutrienti == list(NUTRIENTI_PCA)
    assert dati.numero_alimenti_anagrafica == 9
    assert dati.numero_alimenti_cotti == 1


def test_bevande_alcoliche_incluse(motore):
    dati = carica_dati_pca(motore)
    vino = dati.valori.set_index("codice_alimento").loc["000003"]
    assert vino["categoria"] == "Bevande alcoliche"
    assert vino["Alcool (g)"] == 9.5


def test_fibra_mancante_resta_da_imputare_e_non_esclude(motore):
    dati = carica_dati_pca(motore)
    tabella = dati.valori.set_index("codice_alimento")
    assert math.isnan(tabella.at["000004", FIBRA])
    assert math.isnan(tabella.at["000005", FIBRA])
    per_codice = {v["codice_alimento"]: v for v in dati.da_imputare}
    assert set(per_codice) == {"000004", "000005"}
    assert per_codice["000004"]["motivo"] == "riga_nutriente_assente"
    assert per_codice["000004"]["categoria"] == "Prodotti vari"
    assert per_codice["000005"]["motivo"] == "valore_mancante"
    assert not set(per_codice) & set(dati.codici_esclusi)


def test_tracce_valgono_valore_tracce_e_non_sono_imputate(motore):
    dati = carica_dati_pca(motore)
    olio = dati.valori.set_index("codice_alimento").loc["000006"]
    assert olio[FIBRA] == VALORE_TRACCE
    assert olio["Proteine (g)"] == VALORE_TRACCE
    assert dati.numero_tracce[FIBRA] == 1
    assert "000006" not in {v["codice_alimento"] for v in dati.da_imputare}


def test_problemi_non_imputabili_escludono_con_motivo(motore):
    dati = carica_dati_pca(motore)
    assert dati.codici_esclusi == ["000007", "000008", "000009"]
    per_codice = {v["codice_alimento"]: v for v in dati.esclusi}
    assert (per_codice["000007"]["nutriente"], per_codice["000007"]["motivo"]) == (
        "Lipidi (g)", "valore_mancante")
    # Un valore negativo di fibra è un errore di dati, non un mancante da imputare.
    assert (per_codice["000008"]["nutriente"], per_codice["000008"]["motivo"]) == (
        FIBRA, "valore_negativo")
    assert (per_codice["000009"]["nutriente"], per_codice["000009"]["motivo"]) == (
        "Carboidrati disponibili (g)", "riga_nutriente_assente")
    assert "000002" not in per_codice


def test_senza_nutrienti_imputabili_la_fibra_mancante_esclude(motore):
    dati = carica_dati_pca(motore, nutrienti_imputabili=())
    assert {"000004", "000005"} <= set(dati.codici_esclusi)
    assert dati.da_imputare == []


def test_alimento_senza_riga_di_cottura_blocca(motore):
    with Session(motore) as sessione:
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}
        _alimento(sessione, "000010", "Senza cottura", cottura=False)
        sessione.commit()
    with pytest.raises(DatiNonCoerentiError, match="000010"):
        carica_dati_pca(motore)


def test_parametri_non_validi(motore):
    with pytest.raises(DatiNonCoerentiError, match="Inesistente"):
        carica_dati_pca(motore, nutrienti=["Proteine (g)", "Inesistente (g)"], nutrienti_imputabili=())
    with pytest.raises(ValueError, match="non tra le variabili"):
        carica_dati_pca(motore, nutrienti=["Proteine (g)", "Lipidi (g)"])
    with pytest.raises(TypeError):
        carica_dati_pca(motore, nutrienti_imputabili=FIBRA)
