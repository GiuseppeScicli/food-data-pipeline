"""Lettura delle vitamine, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per le query di lettura usate qui; non prova
il comportamento specifico di PostgreSQL (es. la transazione READ ONLY).
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import (
    Angrafica_alimenti,
    Corpovitamine,
    CotturaAlimento,
    Tecnica,
    Valore_vitamina,
    Vitamina,
)
from analisi.vitamine.caricamento import (
    MOTIVO_CORPO_ASSENTE,
    VALORE_TRACCE,
    VITAMINE,
    DatiNonCoerentiError,
    carica_vitamine,
)


pytestmark = [pytest.mark.integration]

TIAMINA, RIBOFLAVINA, NIACINA, VITAMINA_A, VITAMINA_C = VITAMINE
CATALOGO = [*VITAMINE, "Vitamina B6 (mg)", "Folati (μg)"]
COMPLETI = {v: float(i + 1) for i, v in enumerate(VITAMINE)}
COMPLETI.update({"Vitamina B6 (mg)": 0.3, "Folati (μg)": 40.0})
SOLO_TRACCE = dict.fromkeys(VITAMINE, "tr")


def _senza(vitamina):
    return {k: v for k, v in COMPLETI.items() if k != vitamina}


def _alimento(sessione, codice, nome, *, cotto=False, crudo=None, valori=COMPLETI,
              cottura=True, corpo=True, categoria="Verdure e ortaggi"):
    sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=nome, categoria=categoria))
    if cottura:
        sessione.add(CotturaAlimento(
            codice_alimento=codice, stato_cottura=cotto, codice_alimento_crudo=crudo,
        ))
    if not corpo:
        return
    riga_corpo = Corpovitamine(codice_alimento=codice)
    sessione.add(riga_corpo)
    sessione.flush()
    for vitamina, valore in valori.items():
        numero, testo = (None, valore) if isinstance(valore, str) else (valore, None)
        sessione.add(Valore_vitamina(
            id_corpovitamine=riga_corpo.id, id_vitamina=sessione.ids[vitamina],
            id_tecnica=1, valore=numero, valore_testuale=testo,
        ))


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add(Tecnica(id=1, tipo_tecnica="Analitica"))
        sessione.add_all(
            Vitamina(id=i, nome_vitamina=n, unita_di_misura="mg")
            for i, n in enumerate(CATALOGO, start=1)
        )
        sessione.flush()
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}

        _alimento(sessione, "000001", "Spinaci, crudi")
        _alimento(sessione, "000002", "Spinaci, cotti", cotto=True, crudo="000001")
        _alimento(sessione, "000003", "Pane", categoria="Cereali e derivati",
                  valori={**COMPLETI, VITAMINA_A: "tr", VITAMINA_C: "tr"})
        _alimento(sessione, "000004", "Senza corpo", corpo=False)
        _alimento(sessione, "000005", "Senza niacina", valori=_senza(NIACINA))
        _alimento(sessione, "000006", "Vitamina C vuota", valori={**COMPLETI, VITAMINA_C: "-"})
        _alimento(sessione, "000007", "Negativo", valori={**COMPLETI, TIAMINA: -1.0})
        _alimento(sessione, "000008", "Senza folati", valori=_senza("Folati (μg)"))
        _alimento(sessione, "000009", "Olio", categoria="Oli e grassi", valori=SOLO_TRACCE)
        _alimento(sessione, "000010", "Cotto senza corpo", cotto=True, crudo="000001", corpo=False)
        sessione.commit()
    yield motore
    motore.dispose()


def test_matrice_con_i_non_cotti_completi(motore):
    dati = carica_vitamine(motore)
    assert dati.valori["codice_alimento"].tolist() == ["000001", "000003", "000008", "000009"]
    assert list(dati.valori.columns) == ["codice_alimento", "nome_alimento", "categoria", *VITAMINE]
    assert dati.variabili == list(VITAMINE)
    assert dati.numero_alimenti_anagrafica == 10
    assert dati.numero_alimenti_cotti == 2
    assert not dati.valori[dati.variabili].isna().any().any()
    spinaci = dati.valori.set_index("codice_alimento").loc["000001"]
    assert spinaci[VITAMINA_A] == COMPLETI[VITAMINA_A]


@pytest.mark.regression
def test_nomi_delle_vitamine_come_nel_database():
    # La Vitamina A RE è scritta con la μ greca (U+03BC), come nella tabella vitamina del CREA.
    assert VITAMINE == (
        "Tiamina (mg)", "Riboflavina (mg)", "Niacina (mg)",
        "Vitamina A retinolo equivalente (μg)", "Vitamina C (mg)",
    )


def test_vitamine_fuori_dalla_selezione_non_contano(motore):
    # I folati mancano ma non sono tra le variabili: l'alimento resta.
    dati = carica_vitamine(motore)
    assert "000008" in dati.valori["codice_alimento"].tolist()
    assert "Folati (μg)" not in dati.valori.columns


def test_tracce_valgono_valore_tracce_e_sono_contate(motore):
    dati = carica_vitamine(motore)
    pane = dati.valori.set_index("codice_alimento").loc["000003"]
    assert pane[VITAMINA_C] == VALORE_TRACCE
    assert pane[VITAMINA_A] == VALORE_TRACCE
    assert pane[TIAMINA] == COMPLETI[TIAMINA]
    assert dati.numero_tracce[VITAMINA_C] == 2  # pane e olio
    assert dati.numero_tracce[TIAMINA] == 1  # solo l'olio
    assert set(dati.numero_tracce) == set(VITAMINE)


def test_alimento_con_sole_tracce_incluso_e_registrato(motore):
    dati = carica_vitamine(motore)
    assert dati.codici_solo_tracce == ["000009"]
    olio = dati.valori.set_index("codice_alimento").loc["000009"]
    assert (olio[list(VITAMINE)] == VALORE_TRACCE).all()


def test_mancanti_e_valori_non_validi_escludono_con_motivo(motore):
    dati = carica_vitamine(motore)
    assert dati.codici_esclusi == ["000004", "000005", "000006", "000007"]
    per_codice = {v["codice_alimento"]: v for v in dati.esclusi}
    assert len(dati.esclusi) == 4
    assert (per_codice["000004"]["vitamina"], per_codice["000004"]["motivo"]) == (
        None, MOTIVO_CORPO_ASSENTE)
    assert (per_codice["000005"]["vitamina"], per_codice["000005"]["motivo"]) == (
        NIACINA, "riga_nutriente_assente")
    assert (per_codice["000006"]["vitamina"], per_codice["000006"]["motivo"]) == (
        VITAMINA_C, "valore_mancante")
    assert per_codice["000006"]["valore_originale"] == "-"
    assert (per_codice["000007"]["vitamina"], per_codice["000007"]["motivo"]) == (
        TIAMINA, "valore_negativo")
    assert all(v["descrizione_motivo"] for v in dati.esclusi)


def test_cotti_esclusi_senza_essere_errori(motore):
    dati = carica_vitamine(motore)
    codici = set(dati.valori["codice_alimento"]) | set(dati.codici_esclusi)
    assert not codici & {"000002", "000010"}


def test_nessuna_categoria_esclusa(motore):
    categorie = set(carica_vitamine(motore).valori["categoria"])
    assert categorie == {"Verdure e ortaggi", "Cereali e derivati", "Oli e grassi"}


def test_alimento_senza_riga_di_cottura_blocca(motore):
    with Session(motore) as sessione:
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}
        _alimento(sessione, "000011", "Senza cottura", cottura=False)
        sessione.commit()
    with pytest.raises(DatiNonCoerentiError, match="000011"):
        carica_vitamine(motore)


def test_parametri_non_validi(motore):
    with pytest.raises(DatiNonCoerentiError, match="Inesistente"):
        carica_vitamine(motore, vitamine=(TIAMINA, "Inesistente"))
    with pytest.raises(ValueError, match="duplicati"):
        carica_vitamine(motore, vitamine=(TIAMINA, TIAMINA))
    with pytest.raises(ValueError, match="duplicati"):
        carica_vitamine(motore, vitamine=())
    with pytest.raises(TypeError):
        carica_vitamine(motore, vitamine=TIAMINA)


@pytest.mark.unit
def test_etichette_per_100g_con_il_simbolo_micro():
    from analisi.vitamine.comune import etichetta_per_100g

    assert etichetta_per_100g("Tiamina (mg)") == "Tiamina (mg/100 g)"
    assert etichetta_per_100g(VITAMINA_A) == "Vitamina A retinolo equivalente (µg/100 g)"
    assert etichetta_per_100g("Senza unità") == "Senza unità"
