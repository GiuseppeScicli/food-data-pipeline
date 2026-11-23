"""Lettura dei macronutrienti dal database, verificata su SQLite in memoria.

SQLite sostituisce PostgreSQL solo per le query di lettura usate qui; non prova
il comportamento specifico di PostgreSQL (es. la transazione READ ONLY).
"""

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
from analisi.macro.clustering.gerarchico.caricamento import (
    MACRONUTRIENTI,
    MOTIVO_RIGA_ASSENTE,
    MOTIVO_VALORE_MANCANTE,
    VALORE_TRACCE,
    DatiNonCoerentiError,
    carica_macronutrienti,
)


pytestmark = [pytest.mark.integration]

# "Fibra totale (g)" è nel catalogo ma non tra le variabili: non deve influire.
CATALOGO = [*MACRONUTRIENTI, "Fibra totale (g)", "Acqua (g)"]
COMPLETI = {
    "Proteine (g)": 10.0,
    "Lipidi (g)": 2.0,
    "Carboidrati disponibili (g)": 60.0,
    "Fibra totale (g)": 3.0,
}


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
        _alimento(sessione, "000003", "Olio", valori={**COMPLETI, "Proteine (g)": "tr"})
        _alimento(sessione, "000004", "Spezia", valori={**COMPLETI, "Lipidi (g)": "-"})
        senza_carboidrati = {k: v for k, v in COMPLETI.items() if k != "Carboidrati disponibili (g)"}
        _alimento(sessione, "000005", "Tè", valori=senza_carboidrati)
        senza_fibra = {k: v for k, v in COMPLETI.items() if k != "Fibra totale (g)"}
        _alimento(sessione, "000006", "Pane", valori=senza_fibra)
        _alimento(sessione, "000007", "Vino", categoria="Bevande alcoliche")
        sessione.commit()
    yield motore
    motore.dispose()


def test_matrice_contiene_solo_crudi_completi(motore):
    dati = carica_macronutrienti(motore)
    # 000006 non ha la fibra, che non è tra le variabili: resta incluso.
    assert dati.valori["codice_alimento"].tolist() == ["000001", "000003", "000006"]
    assert list(dati.valori.columns) == ["codice_alimento", "nome_alimento", *MACRONUTRIENTI]
    assert MACRONUTRIENTI == ("Proteine (g)", "Lipidi (g)", "Carboidrati disponibili (g)")
    assert dati.numero_alimenti_anagrafica == 7
    assert dati.numero_alimenti_cotti == 1


def test_categoria_esclusa_contata_e_non_registrata_come_errore(motore):
    dati = carica_macronutrienti(motore)
    assert "000007" not in dati.valori["codice_alimento"].tolist()
    assert dati.esclusi_per_categoria == {"Bevande alcoliche": 1}
    assert "000007" not in dati.codici_esclusi


def test_senza_categorie_escluse_la_bevanda_rientra(motore):
    dati = carica_macronutrienti(motore, categorie_escluse=())
    assert "000007" in dati.valori["codice_alimento"].tolist()
    assert dati.esclusi_per_categoria == {}


def test_categoria_inesistente_blocca(motore):
    with pytest.raises(DatiNonCoerentiError, match="Bevande alcolice"):
        carica_macronutrienti(motore, categorie_escluse=["Bevande alcolice"])
    with pytest.raises(TypeError):
        carica_macronutrienti(motore, categorie_escluse="Bevande alcoliche")


def test_tracce_valgono_valore_tracce(motore):
    dati = carica_macronutrienti(motore)
    olio = dati.valori.set_index("codice_alimento").loc["000003"]
    assert olio["Proteine (g)"] == VALORE_TRACCE
    assert dati.numero_tracce["Proteine (g)"] == 1


def test_esclusi_registrati_con_motivo(motore):
    dati = carica_macronutrienti(motore)
    assert dati.codici_esclusi == ["000004", "000005"]
    per_codice = {v["codice_alimento"]: v for v in dati.esclusi}
    assert per_codice["000004"]["motivo"] == MOTIVO_VALORE_MANCANTE
    assert per_codice["000004"]["nutriente"] == "Lipidi (g)"
    assert per_codice["000004"]["valore_originale"] == "-"
    assert per_codice["000005"]["motivo"] == MOTIVO_RIGA_ASSENTE
    assert per_codice["000005"]["nutriente"] == "Carboidrati disponibili (g)"
    # Il cotto non è un errore di dati: non compare tra gli esclusi.
    assert "000002" not in per_codice


def test_alimento_senza_riga_di_cottura_blocca(motore):
    with Session(motore) as sessione:
        sessione.ids = {n: i for i, n in enumerate(CATALOGO, start=1)}
        _alimento(sessione, "000009", "Senza cottura", cottura=False)
        sessione.commit()
    with pytest.raises(DatiNonCoerentiError, match="000009"):
        carica_macronutrienti(motore)


def test_nutriente_assente_dal_catalogo_blocca(motore):
    with pytest.raises(DatiNonCoerentiError, match="Inesistente"):
        carica_macronutrienti(motore, nutrienti=["Proteine (g)", "Inesistente (g)"])
