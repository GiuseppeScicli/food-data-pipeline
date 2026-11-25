"""Default di K massimo (65, come nei macronutrienti) e impaginazione della legenda dei dendrogrammi."""

from pathlib import Path

import pytest

from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.semantica.clustering_gerarchico import clustering_gerarchico, excel_cluster, grafici


pytestmark = [pytest.mark.unit]


def test_k_massimo_predefinito_e_65_come_la_palette():
    assert grafici.K_MASSIMO == 65
    assert excel_cluster.K_MAX_PREDEFINITO == 65
    assert len(PALETTE) == 65


def test_percorso_excel_predefinito_k2_k65(tmp_path):
    percorso = excel_cluster.percorso_excel(
        tmp_path, excel_cluster.K_MIN_PREDEFINITO, excel_cluster.K_MAX_PREDEFINITO,
    )
    assert percorso.name == "composizione_cluster_K2_K65_gerarchico.xlsx"


def test_riga_di_comando_clustering_usa_k_65(monkeypatch, tmp_path):
    ricevuti = {}
    monkeypatch.setattr(clustering_gerarchico, "carica_embedding_chiavi", lambda **_: object())

    def finto_clustering(_dati, cartella, *, metodo, k_massimo):
        ricevuti.update(cartella=cartella, metodo=metodo, k_massimo=k_massimo)
        return {"numero_chiavi_utilizzate": 0, "numero_alimenti_coperti": 0,
                "numero_chiavi_escluse": 0, "numero_dendrogrammi": 0}

    monkeypatch.setattr(clustering_gerarchico, "esegui_clustering", finto_clustering)
    assert clustering_gerarchico.main(["--cartella-output", str(tmp_path)]) == 0
    assert ricevuti == {"cartella": Path(tmp_path), "metodo": "complete", "k_massimo": 65}


def test_riga_di_comando_excel_usa_k_2_65(monkeypatch, tmp_path):
    ricevuti = {}
    monkeypatch.setattr(excel_cluster, "carica_embedding_chiavi", lambda **_: object())

    def finto_excel(_dati, cartella, *, k_min, k_max, metodo):
        ricevuti.update(k_min=k_min, k_max=k_max, metodo=metodo)
        return excel_cluster.EsitoExcel(
            percorso=excel_cluster.percorso_excel(cartella, k_min, k_max),
            verifica_csv=excel_cluster.CSV_COINCIDE, numero_fogli=0,
        )

    monkeypatch.setattr(excel_cluster, "genera_excel", finto_excel)
    excel_cluster.main(["--cartella-metodo", str(tmp_path)])
    assert ricevuti == {"k_min": 2, "k_max": 65, "metodo": "complete"}


def test_margine_della_legenda_cresce_con_le_righe():
    # 66 voci (65 cluster + collegamenti) su 17 colonne = 4 righe; 3 voci = 1 riga.
    margine_2 = grafici.margine_inferiore_dendrogrammi(2)
    margine_65 = grafici.margine_inferiore_dendrogrammi(65)
    passo = grafici.ALTEZZA_RIGA_LEGENDA / grafici.ALTEZZA_FIGURA
    assert margine_65 - margine_2 == pytest.approx(3 * passo)
    assert grafici.margine_inferiore_dendrogrammi(16) == pytest.approx(margine_2)
    assert grafici.margine_inferiore_dendrogrammi(17) == pytest.approx(margine_2 + passo)
    assert margine_65 < 0.35  # resta spazio per il dendrogramma
