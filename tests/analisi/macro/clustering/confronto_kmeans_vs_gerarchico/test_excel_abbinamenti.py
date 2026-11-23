"""Excel dei cluster abbinati su un caso costruito a mano."""

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import excel_abbinamenti as modulo
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import abbinamenti_per_k
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.stati import COLORI_STATO
from analisi.macro.clustering.gerarchico.caricamento import MACRONUTRIENTI, DatiMacronutrienti
from analisi.macro.clustering.gerarchico.palette import PALETTE


pytestmark = pytest.mark.unit

NOMI = ["Zucca", "Mela", "Pera", "Riso", "Burro", "Olio"]


@pytest.fixture
def caso(tmp_path):
    valori = pd.DataFrame({
        "codice_alimento": [f"00000{i}" for i in range(6)],
        "nome_alimento": NOMI,
        **{n: np.arange(6, dtype=float) + j for j, n in enumerate(MACRONUTRIENTI)},
    })
    dati = DatiMacronutrienti(valori=valori)
    kmeans = {2: np.array([0, 0, 0, 1, 1, 1]), 3: np.array([0, 0, 1, 1, 2, 2])}
    gerarchico = {2: np.array([0, 0, 1, 1, 1, 1]), 3: np.array([0, 0, 1, 1, 1, 2])}
    abbinamenti = abbinamenti_per_k(kmeans, gerarchico, valori[list(MACRONUTRIENTI)].to_numpy())
    percorso = tmp_path / "abbinamenti.xlsx"
    numero_fogli = modulo.scrivi_excel_abbinamenti(abbinamenti, dati, percorso)
    return load_workbook(percorso), numero_fogli, abbinamenti


def _rgb(cella):
    return cella.fill.fgColor.rgb.upper()[-6:]


def test_fogli_e_riepilogo(caso):
    libro, numero_fogli, abbinamenti = caso
    assert numero_fogli == 3 and libro.sheetnames == ["Riepilogo abbinamenti", "K=2", "K=3"]
    foglio = libro["Riepilogo abbinamenti"]
    assert foglio.cell(4, 1).value == "K" and foglio.cell(4, 9).value == "Jaccard"
    righe = list(foglio.iter_rows(min_row=5, values_only=True))
    assert len(righe) == 2 + 3
    k, km, ge, n_km, n_ge, comuni, solo_km, solo_ge, jac, debole = righe[1][:10]
    assert (k, km, ge, n_km, n_ge, comuni, solo_km, solo_ge) == (2, 2, 2, 3, 4, 3, 0, 1)
    assert not debole  # cella vuota: openpyxl la rilegge come None
    assert jac == pytest.approx(0.75)
    assert righe[1][10:13] == pytest.approx(abbinamenti[2][1]["centroide_kmeans"])
    assert _rgb(foglio.cell(6, 2)) == PALETTE[1].lstrip("#").upper()


def test_blocchi_affiancati_con_alimenti_in_comune_sulla_stessa_riga(caso):
    libro, _, _ = caso
    foglio = libro["K=2"]
    colonna_ge = modulo.COLONNA_GERARCHICO
    assert foglio.cell(4, 1).value.startswith("Cluster k-means 1 (3 alimenti) ↔ cluster gerarchico 1 (2)")
    assert foglio.cell(5, 1).value == "Stato"
    assert foglio.cell(5, 2).value == "K-means: Cluster"
    assert foglio.cell(5, colonna_ge).value == "Gerarchico: Cluster"
    # Coppia 1: in comune Mela e Zucca (ordine di nome), poi Pera solo k-means.
    righe = [[foglio.cell(r, c).value for c in (1, 4, colonna_ge + 2)] for r in (6, 7, 8)]
    assert righe == [["in comune", "Mela", "Mela"], ["in comune", "Zucca", "Zucca"], ["solo k-means", "Pera", None]]
    assert _rgb(foglio.cell(8, 1)) == COLORI_STATO["solo k-means"].lstrip("#").upper()
    assert foglio.cell(6, 5).value == pytest.approx(1.0)  # proteine di Mela (indice 1)
    # Coppia 2 dopo una riga vuota: tre in comune e Pera solo gerarchico.
    assert foglio.cell(10, 1).value.startswith("Cluster k-means 2")
    stati = [foglio.cell(r, 1).value for r in range(12, 16)]
    assert stati == ["in comune"] * 3 + ["solo gerarchico"]
    assert foglio.cell(15, 4).value is None and foglio.cell(15, colonna_ge + 2).value == "Pera"


def test_abbinamento_debole_evidenziato(tmp_path):
    valori = pd.DataFrame({
        "codice_alimento": [f"{i:06d}" for i in range(10)],
        "nome_alimento": [f"A{i}" for i in range(10)],
        **{n: np.zeros(10) for n in MACRONUTRIENTI},
    })
    abbinamenti = abbinamenti_per_k(
        {2: np.array([0] * 9 + [1])}, {2: np.array([0] * 3 + [1] * 7)}, np.zeros((10, 3)),
    )
    percorso = tmp_path / "a.xlsx"
    modulo.scrivi_excel_abbinamenti(abbinamenti, DatiMacronutrienti(valori=valori), percorso)
    libro = load_workbook(percorso)
    assert libro["Riepilogo abbinamenti"].cell(6, 10).value == modulo.TESTO_DEBOLE
    assert libro["K=2"]["A2"].value.startswith("2 coppie, 1 deboli")
    titoli = [
        c.value for c in libro["K=2"]["A"]
        if isinstance(c.value, str) and c.value.startswith("Cluster k-means 2")
    ]
    assert titoli and titoli[0].endswith("abbinamento debole")


def test_senza_abbinamenti_non_scrive(tmp_path):
    with pytest.raises(ValueError, match="Nessun abbinamento"):
        modulo.scrivi_excel_abbinamenti({}, None, tmp_path / "a.xlsx")
    assert not (tmp_path / "a.xlsx").exists()
