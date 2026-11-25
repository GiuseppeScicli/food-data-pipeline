"""Lettura degli aminoacidi, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per le query di lettura usate qui; non prova
il comportamento specifico di PostgreSQL (es. la transazione READ ONLY).
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.alimenti import (
    Aminoacido,
    Angrafica_alimenti,
    Corpoaminoacidi,
    CotturaAlimento,
    Tecnica,
    Valore_aminoacido,
)
from analisi.aminoacidi.caricamento import (
    CATEGORIE_ESCLUSE,
    COMPONENTI,
    MOTIVO_CORPO_ASSENTE,
    VALORE_TRACCE,
    VARIABILI,
    DatiNonCoerentiError,
    carica_aminoacidi,
)


pytestmark = [pytest.mark.integration]

CATALOGO = [*COMPONENTI, "Prolina", "Aminoacido limitante", "Indice Chimico"]
COMPLETI = {c: float(i + 1) for i, c in enumerate(COMPONENTI)}
COMPLETI.update({"Prolina": 9.0, "Aminoacido limitante": "Lisina", "Indice Chimico": 80.0})
SOLO_TRACCE = {**dict.fromkeys(COMPONENTI, "tr"), "Aminoacido limitante": "Lisina"}


def _senza(aminoacido):
    return {k: v for k, v in COMPLETI.items() if k != aminoacido}


def _alimento(sessione, codice, nome, *, cotto=False, crudo=None, valori=COMPLETI,
              cottura=True, corpo=True, categoria="Carni fresche"):
    sessione.add(Angrafica_alimenti(codice_alimento=codice, nome_alimento=nome, categoria=categoria))
    if cottura:
        sessione.add(CotturaAlimento(
            codice_alimento=codice, stato_cottura=cotto, codice_alimento_crudo=crudo,
        ))
    if not corpo:
        return
    riga_corpo = Corpoaminoacidi(codice_alimento=codice)
    sessione.add(riga_corpo)
    sessione.flush()
    for aminoacido, valore in valori.items():
        numero, testo = (None, valore) if isinstance(valore, str) else (valore, None)
        sessione.add(Valore_aminoacido(
            id_corpoaminoacidi=riga_corpo.id, id_aminoacido=sessione.ids[aminoacido],
            id_tecnica=1, valore=numero, valore_testuale=testo,
        ))


@pytest.fixture
def motore():
    motore = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(motore)
    with Session(motore) as sessione:
        sessione.add(Tecnica(id=1, tipo_tecnica="Analitica"))
        sessione.add_all(
            Aminoacido(id=i, nome_aminoacido=n, unita_di_misura="Non specificata")
            for i, n in enumerate(CATALOGO, start=1)
        )
        sessione.flush()
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}

        _alimento(sessione, "000001", "Manzo, crudo")
        _alimento(sessione, "000002", "Manzo, cotto", cotto=True, crudo="000001")
        _alimento(sessione, "000003", "Pane", categoria="Cereali e derivati",
                  valori={**COMPLETI, "Cistina": "tr", "Triptofano": "tr"})
        _alimento(sessione, "000004", "Senza corpo", corpo=False)
        _alimento(sessione, "000005", "Senza lisina", valori=_senza("Lisina"))
        _alimento(sessione, "000006", "Cistina vuota", valori={**COMPLETI, "Cistina": "-"})
        _alimento(sessione, "000007", "Negativo", valori={**COMPLETI, "Valina": -1.0})
        _alimento(sessione, "000008", "Senza prolina", valori=_senza("Prolina"))
        _alimento(sessione, "000009", "Vino", categoria="Bevande alcoliche", valori=SOLO_TRACCE)
        _alimento(sessione, "000010", "Cotto senza corpo", cotto=True, crudo="000001", corpo=False)
        sessione.commit()
    yield motore
    motore.dispose()


def test_matrice_con_i_non_cotti_completi(motore):
    dati = carica_aminoacidi(motore)
    assert dati.valori["codice_alimento"].tolist() == ["000001", "000003", "000008"]
    assert list(dati.valori.columns) == ["codice_alimento", "nome_alimento", "categoria", *VARIABILI]
    assert dati.variabili == list(VARIABILI)
    assert len(dati.variabili) == 9
    assert dati.numero_alimenti_anagrafica == 10
    assert dati.numero_alimenti_cotti == 2
    assert not dati.valori[dati.variabili].isna().any().any()


def test_somme_delle_componenti(motore):
    manzo = carica_aminoacidi(motore).valori.set_index("codice_alimento").loc["000001"]
    assert manzo["Metionina + Cistina"] == pytest.approx(COMPLETI["Metionina"] + COMPLETI["Cistina"])
    assert manzo["Fenilalanina + Tirosina"] == pytest.approx(
        COMPLETI["Fenilalanina"] + COMPLETI["Tirosina"])
    assert manzo["Lisina"] == COMPLETI["Lisina"]


def test_aminoacidi_fuori_dalla_selezione_non_contano(motore):
    # La prolina manca ma non è tra le variabili: l'alimento resta.
    dati = carica_aminoacidi(motore)
    assert "000008" in dati.valori["codice_alimento"].tolist()
    assert "Prolina" not in dati.valori.columns


def test_tracce_valgono_valore_tracce_anche_nelle_somme(motore):
    dati = carica_aminoacidi(motore, categorie_escluse=())
    pane = dati.valori.set_index("codice_alimento").loc["000003"]
    assert pane["Triptofano"] == VALORE_TRACCE
    assert pane["Metionina + Cistina"] == pytest.approx(COMPLETI["Metionina"] + VALORE_TRACCE)
    assert dati.numero_tracce["Cistina"] == 2  # pane e vino
    assert dati.numero_tracce["Lisina"] == 1  # solo il vino


@pytest.mark.regression
def test_tracce_contate_per_variabile_se_almeno_una_componente_in_tracce(motore):
    # Nel pane solo la Cistina è in tracce: conta per Metionina + Cistina, non per Fenilalanina + Tirosina.
    tracce = carica_aminoacidi(motore, categorie_escluse=()).numero_tracce_variabili
    assert set(tracce) == set(VARIABILI)
    assert tracce["Metionina + Cistina"] == 2  # pane e vino
    assert tracce["Triptofano"] == 2  # pane e vino
    assert tracce["Fenilalanina + Tirosina"] == 1  # solo il vino
    assert tracce["Lisina"] == 1  # solo il vino


def test_alimento_con_sole_tracce_incluso_e_registrato(motore):
    # Senza esclusione per categoria il vino (sole tracce) entra ed è registrato.
    dati = carica_aminoacidi(motore, categorie_escluse=())
    assert dati.codici_solo_tracce == ["000009"]
    vino = dati.valori.set_index("codice_alimento").loc["000009"]
    assert vino["Istidina"] == VALORE_TRACCE
    assert vino["Fenilalanina + Tirosina"] == pytest.approx(2 * VALORE_TRACCE)


def test_mancanti_e_valori_non_validi_escludono_con_motivo(motore):
    dati = carica_aminoacidi(motore)
    assert dati.codici_esclusi == ["000004", "000005", "000006", "000007"]
    per_codice = {v["codice_alimento"]: v for v in dati.esclusi}
    assert len(dati.esclusi) == 4
    assert (per_codice["000004"]["aminoacido"], per_codice["000004"]["motivo"]) == (
        None, MOTIVO_CORPO_ASSENTE)
    assert (per_codice["000005"]["aminoacido"], per_codice["000005"]["motivo"]) == (
        "Lisina", "riga_nutriente_assente")
    assert (per_codice["000006"]["aminoacido"], per_codice["000006"]["motivo"]) == (
        "Cistina", "valore_mancante")
    assert per_codice["000006"]["valore_originale"] == "-"
    assert (per_codice["000007"]["aminoacido"], per_codice["000007"]["motivo"]) == (
        "Valina", "valore_negativo")
    assert all(v["descrizione_motivo"] for v in dati.esclusi)


def test_categorie_escluse_predefinite():
    assert CATEGORIE_ESCLUSE == ("Bevande alcoliche",)


@pytest.mark.regression
def test_bevande_alcoliche_escluse_senza_essere_errori(motore):
    # Proteine in tracce: il profilo per 100 g di proteine non è definito.
    dati = carica_aminoacidi(motore)
    assert "000009" not in dati.valori["codice_alimento"].tolist()
    assert "000009" not in dati.codici_esclusi
    assert dati.esclusi_per_categoria == {"Bevande alcoliche": 1}
    assert dati.codici_solo_tracce == []
    assert dati.numero_tracce["Cistina"] == 1  # solo il pane
    assert dati.numero_tracce["Lisina"] == 0
    assert dati.numero_tracce_variabili["Fenilalanina + Tirosina"] == 0


def test_senza_categorie_escluse_nessun_conteggio(motore):
    dati = carica_aminoacidi(motore, categorie_escluse=())
    assert dati.esclusi_per_categoria == {}
    assert "000009" in dati.valori["codice_alimento"].tolist()


def test_categoria_da_escludere_inesistente_blocca(motore):
    with pytest.raises(DatiNonCoerentiError, match="Inesistente"):
        carica_aminoacidi(motore, categorie_escluse=("Inesistente",))
    with pytest.raises(TypeError):
        carica_aminoacidi(motore, categorie_escluse="Bevande alcoliche")


def test_cotti_esclusi_senza_essere_errori(motore):
    dati = carica_aminoacidi(motore)
    codici = set(dati.valori["codice_alimento"]) | set(dati.codici_esclusi)
    assert not codici & {"000002", "000010"}


def test_alimento_senza_riga_di_cottura_blocca(motore):
    with Session(motore) as sessione:
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}
        _alimento(sessione, "000011", "Senza cottura", cottura=False)
        sessione.commit()
    with pytest.raises(DatiNonCoerentiError, match="000011"):
        carica_aminoacidi(motore)


def test_parametri_non_validi(motore):
    with pytest.raises(DatiNonCoerentiError, match="Inesistente"):
        carica_aminoacidi(motore, variabili={"Lisina": ("Lisina",), "X": ("Inesistente",)})
    with pytest.raises(ValueError, match="più variabili"):
        carica_aminoacidi(motore, variabili={"A": ("Lisina",), "B": ("Lisina", "Valina")})
    with pytest.raises(ValueError, match="duplicate"):
        carica_aminoacidi(motore, variabili={"A": ("Lisina", "Lisina")})
    with pytest.raises(TypeError):
        carica_aminoacidi(motore, variabili={"A": "Lisina"})
    with pytest.raises(ValueError, match="non vuoto"):
        carica_aminoacidi(motore, variabili={})
