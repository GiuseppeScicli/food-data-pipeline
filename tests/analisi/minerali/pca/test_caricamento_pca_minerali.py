"""Lettura dei minerali per la PCA, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per le query di lettura usate qui; non prova
il comportamento specifico di PostgreSQL (es. la transazione READ ONLY).
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import (
    Angrafica_alimenti,
    Corpominerale,
    CotturaAlimento,
    Minerale,
    Tecnica,
    Valore_minerale,
)
from analisi.minerali.pca.caricamento import (
    MINERALI_PCA,
    MOTIVO_CORPO_ASSENTE,
    VALORE_TRACCE,
    DatiNonCoerentiError,
    carica_dati_pca_minerali,
)


pytestmark = [pytest.mark.integration]

SODIO = "Sodio (mg)"
CATALOGO = [*MINERALI_PCA, "Magnesio (mg)"]
COMPLETI = {
    "Calcio (mg)": 20.0,
    "Ferro (mg)": 1.5,
    "Fosforo (mg)": 120.0,
    "Potassio (mg)": 300.0,
    SODIO: 5.0,
    "Magnesio (mg)": 30.0,
}


def _senza(minerale):
    return {k: v for k, v in COMPLETI.items() if k != minerale}


def _alimento(sessione, codice, nome, *, cotto=False, crudo=None, valori=COMPLETI,
              cottura=True, corpo=True, categoria="Verdure"):
    sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=nome, categoria=categoria))
    if cottura:
        sessione.add(CotturaAlimento(
            codice_alimento=codice, stato_cottura=cotto, codice_alimento_crudo=crudo,
        ))
    if not corpo:
        return
    riga_corpo = Corpominerale(codice_alimento=codice)
    sessione.add(riga_corpo)
    sessione.flush()
    for minerale, valore in valori.items():
        numero, testo = (None, valore) if isinstance(valore, str) else (valore, None)
        sessione.add(Valore_minerale(
            id_corpominerale=riga_corpo.id, id_minerale=sessione.ids[minerale],
            id_tecnica=1, valore=numero, valore_testuale=testo,
        ))


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add(Tecnica(id=1, tipo_tecnica="Analitica"))
        sessione.add_all(
            Minerale(id=i, nome_minerale=n, unita_di_misura="mg")
            for i, n in enumerate(CATALOGO, start=1)
        )
        sessione.flush()
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}

        _alimento(sessione, "000001", "Carota, cruda")
        _alimento(sessione, "000002", "Carota, cotta", cotto=True, crudo="000001")
        _alimento(sessione, "000003", "Olio", categoria="Oli e grassi",
                  valori={**COMPLETI, "Ferro (mg)": "tr", SODIO: "tr"})
        _alimento(sessione, "000004", "Senza corpo", corpo=False)
        _alimento(sessione, "000005", "Senza sodio", valori=_senza(SODIO))
        _alimento(sessione, "000006", "Sodio vuoto", valori={**COMPLETI, SODIO: "-"})
        _alimento(sessione, "000007", "Negativo", valori={**COMPLETI, "Calcio (mg)": -1.0})
        _alimento(sessione, "000008", "Senza magnesio", valori=_senza("Magnesio (mg)"))
        _alimento(sessione, "000009", "Cotto senza corpo", cotto=True, crudo="000001", corpo=False)
        sessione.commit()
    yield motore
    motore.dispose()


def test_matrice_con_i_non_cotti_completi(motore):
    dati = carica_dati_pca_minerali(motore)
    assert dati.valori["codice_alimento"].tolist() == ["000001", "000003", "000008"]
    assert list(dati.valori.columns) == ["codice_alimento", "nome_alimento", "categoria", *MINERALI_PCA]
    assert dati.minerali == list(MINERALI_PCA)
    assert dati.numero_alimenti_anagrafica == 9
    assert dati.numero_alimenti_cotti == 2
    assert not dati.valori[list(MINERALI_PCA)].isna().any().any()


def test_minerali_fuori_dalla_selezione_non_contano(motore):
    # Il magnesio manca ma non è tra le variabili: l'alimento resta.
    dati = carica_dati_pca_minerali(motore)
    assert "000008" in dati.valori["codice_alimento"].tolist()
    assert "Magnesio (mg)" not in dati.valori.columns


def test_tracce_valgono_valore_tracce_e_non_escludono(motore):
    dati = carica_dati_pca_minerali(motore)
    olio = dati.valori.set_index("codice_alimento").loc["000003"]
    assert olio["Ferro (mg)"] == VALORE_TRACCE
    assert olio[SODIO] == VALORE_TRACCE
    assert dati.numero_tracce == {**dict.fromkeys(MINERALI_PCA, 0), "Ferro (mg)": 1, SODIO: 1}


def test_mancanti_e_valori_non_validi_escludono_con_motivo(motore):
    dati = carica_dati_pca_minerali(motore)
    assert dati.codici_esclusi == ["000004", "000005", "000006", "000007"]
    per_codice = {v["codice_alimento"]: v for v in dati.esclusi}
    assert len(dati.esclusi) == 4  # una voce per alimento, anche senza corpominerale
    assert (per_codice["000004"]["minerale"], per_codice["000004"]["motivo"]) == (
        None, MOTIVO_CORPO_ASSENTE)
    assert (per_codice["000005"]["minerale"], per_codice["000005"]["motivo"]) == (
        SODIO, "riga_nutriente_assente")
    assert (per_codice["000006"]["minerale"], per_codice["000006"]["motivo"]) == (
        SODIO, "valore_mancante")
    assert per_codice["000006"]["valore_originale"] == "-"
    assert (per_codice["000007"]["minerale"], per_codice["000007"]["motivo"]) == (
        "Calcio (mg)", "valore_negativo")
    assert per_codice["000007"]["categoria"] == "Verdure"
    assert all(v["descrizione_motivo"] for v in dati.esclusi)


def test_cotti_esclusi_senza_essere_errori(motore):
    dati = carica_dati_pca_minerali(motore)
    codici = set(dati.valori["codice_alimento"]) | set(dati.codici_esclusi)
    assert not codici & {"000002", "000009"}


def test_alimento_senza_riga_di_cottura_blocca(motore):
    with Session(motore) as sessione:
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}
        _alimento(sessione, "000010", "Senza cottura", cottura=False)
        sessione.commit()
    with pytest.raises(DatiNonCoerentiError, match="000010"):
        carica_dati_pca_minerali(motore)


def test_parametri_non_validi(motore):
    with pytest.raises(DatiNonCoerentiError, match="Inesistente"):
        carica_dati_pca_minerali(motore, minerali=["Calcio (mg)", "Inesistente (mg)"])
    with pytest.raises(ValueError, match="duplicati"):
        carica_dati_pca_minerali(motore, minerali=["Calcio (mg)", "Calcio (mg)"])
    with pytest.raises(TypeError):
        carica_dati_pca_minerali(motore, minerali=SODIO)
