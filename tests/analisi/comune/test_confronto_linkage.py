"""Parti comuni del confronto complete vs ward: testi della pagina 3D e controlli dell'Excel degli abbinamenti."""

import numpy as np
import pytest

from analisi.comune.confronto_linkage.excel_abbinamenti import scrivi_excel_abbinamenti
from analisi.comune.confronto_linkage.grafici_interattivi import TESTI_GENERICI, EtichetteGrafico3D
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import abbinamenti_per_k


pytestmark = pytest.mark.unit


def _abbinamenti():
    etichette = np.array([0, 0, 1, 1, 1])
    valori = np.arange(10, dtype=float).reshape(5, 2)
    return abbinamenti_per_k({2: etichette}, {2: etichette}, valori), valori


def test_titolo_della_pagina_nomina_i_dati():
    testi = EtichetteGrafico3D(nome_dati="aminoacidi essenziali", titolo_scheda="x", descrizione_assi="y", unita="z")
    assert testi.titolo == "Confronto 3D dei cluster abbinati: complete vs ward (aminoacidi essenziali)"
    assert "minerali" not in TESTI_GENERICI.titolo


def test_excel_abbinamenti_scrive_le_etichette_indicate(tmp_path):
    from openpyxl import load_workbook

    abbinamenti, valori = _abbinamenti()
    percorso = tmp_path / "a.xlsx"
    fogli = scrivi_excel_abbinamenti(
        abbinamenti, list("abcde"), ["A", "B", "C", "D", "E"], valori, ["X (u)", "Y (u)"], percorso, unita="u",
    )
    assert fogli == 2
    titoli = [c.value for c in load_workbook(percorso)["Riepilogo abbinamenti"][4] if c.value]
    assert titoli[-2:] == ["Media ward X (u)", "Media ward Y (u)"]


def test_excel_abbinamenti_rifiuta_dimensioni_incoerenti(tmp_path):
    abbinamenti, valori = _abbinamenti()
    with pytest.raises(ValueError, match="una colonna per etichetta"):
        scrivi_excel_abbinamenti(abbinamenti, list("abcde"), list("ABCDE"), valori, ["X"], tmp_path / "a.xlsx",
                                 unita="u")
    with pytest.raises(ValueError, match="lunghezze diverse"):
        scrivi_excel_abbinamenti(abbinamenti, list("abcd"), list("ABCDE"), valori, ["X", "Y"],
                                 tmp_path / "a.xlsx", unita="u")
