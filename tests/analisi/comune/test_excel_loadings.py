"""Excel dei loadings di una PCA: tabella ruotata (variabili in riga, componenti in colonna)."""

import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.comune.excel_loadings import (
    PRIMA_RIGA_VALORI,
    RIGA_INTESTAZIONE,
    RIGA_VARIANZA,
    SOGLIA_MASSIMA,
    SOGLIE_CORRELAZIONI,
    scrivi_excel_loadings,
    soglie_loadings,
)


pytestmark = pytest.mark.unit


def _componenti(con_correlazioni=True):
    tabella = pd.DataFrame({
        "componente": ["PC1", "PC2"],
        "varianza_spiegata": [1.5, 0.5],
        "percentuale_varianza_spiegata": [75.0, 25.0],
        "percentuale_varianza_cumulata": [75.0, 100.0],
        "loading Calcio (mg)": [0.6, -0.8],
        "loading Ferro (mg)": [0.8, 0.6],
    })
    if con_correlazioni:
        tabella["correlazione Calcio (mg)"] = [0.73, -0.57]
        tabella["correlazione Ferro (mg)"] = [0.98, 0.42]
    return tabella


def test_loadings_ruotati_con_varianza_sotto_le_componenti(tmp_path):
    percorso = tmp_path / "sotto" / "loadings.xlsx"
    fogli = scrivi_excel_loadings(_componenti(), percorso, titolo="PCA prova", nota_dati="dati z")

    assert fogli == ["Loadings", "Correlazioni", "Varianza"]
    foglio = load_workbook(percorso)["Loadings"]
    assert foglio["A1"].value == "PCA prova — loadings"
    assert foglio["A2"].value == "dati z"
    intestazione = [c.value for c in foglio[RIGA_INTESTAZIONE]]
    assert intestazione == ["Variabile", "PC1", "PC2"]
    assert foglio.cell(RIGA_VARIANZA, 2).value == pytest.approx(0.75)
    assert foglio.cell(RIGA_VARIANZA, 3).value == pytest.approx(0.25)
    righe = [
        [c.value for c in riga]
        for riga in foglio.iter_rows(min_row=PRIMA_RIGA_VALORI)
    ]
    assert righe == [["Calcio (mg)", 0.6, -0.8], ["Ferro (mg)", 0.8, 0.6]]
    assert foglio.freeze_panes == f"B{PRIMA_RIGA_VALORI}"


def test_correlazioni_e_varianza(tmp_path):
    percorso = tmp_path / "loadings.xlsx"
    scrivi_excel_loadings(_componenti(), percorso, titolo="PCA prova", nota_dati="dati z")
    libro = load_workbook(percorso)

    correlazioni = libro["Correlazioni"]
    assert correlazioni.cell(PRIMA_RIGA_VALORI + 1, 1).value == "Ferro (mg)"
    assert correlazioni.cell(PRIMA_RIGA_VALORI + 1, 2).value == pytest.approx(0.98)
    varianza = [[c.value for c in riga] for riga in libro["Varianza"].iter_rows()]
    assert varianza[0] == ["Componente", "Varianza spiegata", "% varianza spiegata", "% varianza cumulata"]
    assert varianza[1] == ["PC1", 1.5, 0.75, 0.75]
    assert varianza[2] == ["PC2", 0.5, 0.25, 1.0]


def test_senza_correlazioni_non_crea_il_foglio(tmp_path):
    fogli = scrivi_excel_loadings(
        _componenti(con_correlazioni=False), tmp_path / "l.xlsx", titolo="PCA", nota_dati="grezzi",
    )
    assert fogli == ["Loadings", "Varianza"]


def test_tabella_senza_loadings_non_scrive_nulla(tmp_path):
    tabella = _componenti().drop(columns=["loading Calcio (mg)", "loading Ferro (mg)"])
    with pytest.raises(ValueError, match="loading"):
        scrivi_excel_loadings(tabella, tmp_path / "l.xlsx", titolo="PCA", nota_dati="z")
    assert not (tmp_path / "l.xlsx").exists()


def _formule_fasce(foglio):
    """Formule delle regole condizionali, nell'ordine in cui Excel le valuta."""
    regole = [r for intervallo in foglio.conditional_formatting for r in intervallo.rules]
    return sorted(regole, key=lambda r: r.priority)


def test_colori_sul_valore_assoluto_dalla_fascia_piu_alta(tmp_path):
    percorso = tmp_path / "loadings.xlsx"
    scrivi_excel_loadings(_componenti(), percorso, titolo="PCA prova", nota_dati="dati z")
    libro = load_workbook(percorso)

    regole = _formule_fasce(libro["Correlazioni"])
    soglie = [float(r.formula[0].split(">=")[1]) for r in regole]
    assert soglie == sorted(SOGLIE_CORRELAZIONI, reverse=True)
    assert all(r.formula[0].startswith(f"ABS(B{PRIMA_RIGA_VALORI})") for r in regole)
    assert all(r.stopIfTrue for r in regole)
    assert regole[0].dxf.font.b is True

    loadings = _formule_fasce(libro["Loadings"])
    soglie = [float(r.formula[0].split(">=")[1]) for r in loadings]
    assert soglie == pytest.approx(sorted(soglie_loadings(2), reverse=True), abs=1e-6)
    assert "1/√p = 0,71" in libro["Loadings"]["A5"].value


def test_soglie_loadings_dipendono_dal_numero_di_variabili():
    assert soglie_loadings(9) == pytest.approx((1 / 3, 0.5, 2 / 3))
    assert soglie_loadings(4) == pytest.approx((0.5, 0.75, SOGLIA_MASSIMA))
