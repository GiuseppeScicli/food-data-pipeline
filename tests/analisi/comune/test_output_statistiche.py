"""Funzioni comuni a minerali e aminoacidi: file degli errori, statistiche, standardizzazione."""

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from analisi.comune.output import (
    RADICE_PROGETTO,
    percorsi_leggibili,
    percorsi_relativi,
    riepilogo_esclusioni,
    scrivi_errori,
    scrivi_json,
)
from analisi.comune.statistiche import (
    parametri_standardizzazione,
    standardizza_colonne,
    statistiche_descrittive,
)
from analisi.minerali.pca.calcolo import VarianzaNullaError


pytestmark = pytest.mark.unit

ESCLUSI = [
    {"codice_alimento": "1", "minerale": None, "motivo": "corpo_assente"},
    {"codice_alimento": "2", "minerale": "Sodio (mg)", "motivo": "riga_assente"},
    {"codice_alimento": "2", "minerale": "Ferro (mg)", "motivo": "riga_assente"},
    {"codice_alimento": "3", "minerale": "Sodio (mg)", "motivo": "valore_negativo"},
]


@dataclass
class Dati:
    esclusi: list = field(default_factory=lambda: list(ESCLUSI))

    @property
    def codici_esclusi(self):
        return sorted({v["codice_alimento"] for v in self.esclusi})


def test_riepilogo_esclusioni_conta_valori_e_alimenti_per_motivo():
    conteggi = riepilogo_esclusioni(ESCLUSI, "minerale")
    assert conteggi == {
        "conteggio_per_motivo": {"corpo_assente": 1, "riga_assente": 2, "valore_negativo": 1},
        "alimenti_per_motivo": {"corpo_assente": 1, "riga_assente": 1, "valore_negativo": 1},
        "conteggio_per_minerale": {"Sodio (mg)": 2, "Ferro (mg)": 1},
    }


def test_riepilogo_esclusioni_usa_il_campo_indicato():
    esclusi = [{"codice_alimento": "1", "aminoacido": "Lisina", "motivo": "riga_assente"}]
    assert riepilogo_esclusioni(esclusi, "aminoacido")["conteggio_per_aminoacido"] == {"Lisina": 1}


def test_scrivi_errori_mantiene_chiavi_e_ordine(tmp_path):
    percorso = tmp_path / "sotto" / "errori.json"
    conteggi = scrivi_errori(Dati(), percorso, campo="minerale", descrizioni={"riga_assente": "x"})
    salvato = json.loads(percorso.read_text(encoding="utf-8"))
    assert list(salvato) == [
        "numero_alimenti_esclusi", "numero_valori_problematici", "conteggio_per_motivo",
        "alimenti_per_motivo", "conteggio_per_minerale", "descrizione_motivi", "esclusi",
    ]
    assert salvato["numero_alimenti_esclusi"] == 3
    assert salvato["numero_valori_problematici"] == 4
    assert conteggi["conteggio_per_minerale"] == salvato["conteggio_per_minerale"]


def test_scrivi_json_scrive_utf8_leggibile(tmp_path):
    percorso = tmp_path / "a" / "b.json"
    scrivi_json(percorso, {"unità": "g per 100 g di proteine"})
    assert "unità" in percorso.read_text(encoding="utf-8")


def test_percorsi_leggibili_anche_annidati(tmp_path):
    percorsi = {"csv": tmp_path / "a.csv", "grafici": {"x": tmp_path / "x.png"}}
    assert percorsi_leggibili(percorsi) == {"csv": str(tmp_path / "a.csv"), "grafici": {"x": str(tmp_path / "x.png")}}


@pytest.mark.regression
def test_percorsi_relativi_alla_radice_del_progetto(tmp_path):
    """I riepiloghi versionati non devono contenere percorsi assoluti della macchina."""
    interno = RADICE_PROGETTO / "data" / "analysis" / "pca" / "riepilogo.json"
    contenuto = {
        "percorsi": {"json": str(interno), "grafici": {"png": interno.with_suffix(".png")}},
        "lista": [str(interno), None, 3],
        "esterno": str(tmp_path / "x.csv"),
        "testo": "non e' un percorso",
    }
    assert percorsi_relativi(contenuto, radice=RADICE_PROGETTO) == {
        "percorsi": {
            "json": "data/analysis/pca/riepilogo.json",
            "grafici": {"png": "data/analysis/pca/riepilogo.png"},
        },
        "lista": ["data/analysis/pca/riepilogo.json", None, 3],
        "esterno": str(tmp_path / "x.csv"),
        "testo": "non e' un percorso",
    }


@pytest.mark.regression
def test_scrivi_json_salva_percorsi_relativi(tmp_path):
    destinazione = tmp_path / "riepilogo.json"
    scrivi_json(destinazione, {"percorso": str(RADICE_PROGETTO / "data" / "a.csv")})
    assert json.loads(destinazione.read_text(encoding="utf-8")) == {"percorso": "data/a.csv"}


def test_statistiche_con_mediana_tracce_e_quote():
    valori = pd.DataFrame({"a": [1.0, 2.0, 10.0, 0.0], "b": [5.0, 5.0, 6.0, 7.0], "altro": [0, 0, 0, 0]})
    statistiche = statistiche_descrittive(valori, ["a", "b"], {"a": 3})
    assert list(statistiche) == ["a", "b"]
    assert statistiche["a"]["mediana"] == pytest.approx(1.5)
    assert statistiche["a"]["deviazione_standard"] == pytest.approx(valori["a"].std(ddof=1))
    assert statistiche["a"]["alimenti_con_tracce"] == 3
    assert statistiche["b"]["alimenti_con_tracce"] == 0
    assert statistiche["a"]["alimenti_con_valore_zero"] == 1
    assert sum(s["quota_varianza_non_standardizzata"] for s in statistiche.values()) == pytest.approx(1.0)


def test_statistiche_casi_limite():
    vuota = pd.DataFrame({"a": pd.Series([], dtype=float)})
    assert statistiche_descrittive(vuota, ["a"]) == {}
    una = statistiche_descrittive(pd.DataFrame({"a": [4.0]}), ["a"])
    assert una["a"]["deviazione_standard"] == 0.0
    assert una["a"]["quota_varianza_non_standardizzata"] is None


def test_standardizza_colonne_e_parametri():
    valori = pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [10.0, 30.0, 20.0], "c": [9.0, 9.0, 9.0]})
    standardizzati, medie, deviazioni = standardizza_colonne(valori, ["a", "b"])
    assert np.allclose(standardizzati.mean(axis=0), 0)
    assert np.allclose(standardizzati.std(axis=0, ddof=1), 1)
    assert parametri_standardizzazione(["a", "b"], medie, deviazioni) == {
        "a": {"media": 2.0, "deviazione_standard": 1.0},
        "b": {"media": 20.0, "deviazione_standard": 10.0},
    }
    with pytest.raises(VarianzaNullaError):
        standardizza_colonne(valori, ["a", "c"])


def test_percorso_come_stringa(tmp_path):
    scrivi_json(str(tmp_path / "x.json"), {})
    assert Path(tmp_path / "x.json").is_file()
