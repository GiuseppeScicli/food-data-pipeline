"""Storia delle divisioni ed Excel delle partizioni, su dati sintetici."""

import copy

import pandas as pd
import pytest
import numpy as np
from openpyxl import load_workbook

from analisi.macro.clustering.gerarchico import excel_cluster as modulo
from analisi.macro.clustering.gerarchico.calcolo import calcola_linkage, storia_divisioni
from analisi.macro.clustering.gerarchico.caricamento import MACRONUTRIENTI, DatiMacronutrienti
from analisi.macro.clustering.gerarchico.clustering_gerarchico import esegui_clustering
from analisi.macro.clustering.gerarchico.palette import PALETTE


# Gruppi ben separati: {a,b,c,d} vicino a 0, {e,f} vicino a 50, {g} a 200. Con il
# linkage completo {e,f} si unisce a {a,b,c,d} (distanza massima 52) prima che a g (150).
VALORI_1D = {"a": 0.0, "b": 1.0, "c": 3.0, "d": 4.0, "e": 50.0, "f": 52.0, "g": 200.0}


def _storia_1d(k_massimo):
    etichette = list(VALORI_1D)
    valori = [[v] for v in VALORI_1D.values()]
    return storia_divisioni(calcola_linkage(valori), etichette, valori, k_massimo)


@pytest.mark.unit
def test_divisioni_lette_dall_alto_con_numerazione_coerente():
    storia = _storia_1d(4)
    k2, k3, k4 = storia
    # K=2: {a..f} (6) resta cluster 1, {g} diventa cluster 2.
    assert (k2["cluster_diviso"], k2["numerosita_cluster_diviso"]) == (1, 7)
    assert [sorted(c) for c in k2["composizione"]] == [list("abcdef"), ["g"]]
    # K=3: il cluster 1 si divide in {a,b,c,d} (resta 1) e {e,f} (nuovo 3).
    assert k3["cluster_diviso"] == 1
    assert [sorted(c) for c in k3["composizione"]] == [list("abcd"), ["g"], ["e", "f"]]
    assert (k3["numerosita_figlio_conservato"], k3["numerosita_nuovo_cluster"]) == (4, 2)
    # K=4: si divide di nuovo il cluster 1; i cluster 2 e 3 restano invariati.
    assert k4["cluster_diviso"] == 1
    assert [sorted(c) for c in k4["composizione"]][1:3] == [["g"], ["e", "f"]]
    assert all(voce["riduzione_varianza_intracluster"] > 0 for voce in storia)
    assert [voce["distanza"] for voce in storia] == sorted(
        (voce["distanza"] for voce in storia), reverse=True
    )


@pytest.mark.unit
def test_storia_valida_supera_la_verifica():
    modulo.verifica_storia(_storia_1d(6), list(VALORI_1D))


@pytest.mark.unit
@pytest.mark.parametrize(
    "guasto, messaggio",
    [
        (lambda s: s[1]["composizione"][0].append("g"), "un solo cluster"),
        (lambda s: s[1]["composizione"].pop(), "attesi 3 cluster"),
        (lambda s: s[1].update(cluster_diviso=2), "cambia senza essere"),
        (lambda s: s[1]["composizione"].__setitem__(
            slice(None), [s[1]["composizione"][2], s[1]["composizione"][1], s[1]["composizione"][0]]
        ), "non ricompongono|cambia senza|più numeroso"),
    ],
)
def test_storia_incoerente_viene_rifiutata(guasto, messaggio):
    storia = copy.deepcopy(_storia_1d(3))
    guasto(storia)
    with pytest.raises(modulo.StoriaNonCoerenteError, match=messaggio):
        modulo.verifica_storia(storia, list(VALORI_1D))


def _dati(numero_alimenti=20):
    righe = [
        {
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i:02d}",
            "Proteine (g)": float((i * 7) % 23),
            "Lipidi (g)": float((i * 11) % 31),
            "Carboidrati disponibili (g)": float((i * 13) % 41),
        }
        for i in range(numero_alimenti)
    ]
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", *MACRONUTRIENTI])
    return DatiMacronutrienti(valori=valori, numero_alimenti_anagrafica=numero_alimenti)


@pytest.mark.smoke
def test_excel_generato_e_coerente_con_il_csv(tmp_path):
    dati = _dati()
    esegui_clustering(dati, tmp_path)
    esito = modulo.genera_excel(dati, tmp_path, k_min=2, k_max=6)

    assert esito.verifica_csv == modulo.CSV_COINCIDE
    assert esito.percorso == tmp_path / "fusioni_clustering" / "composizione_cluster_K2_K6_gerarchico.xlsx"
    libro = load_workbook(esito.percorso)
    assert libro.sheetnames == ["Storia", "K=2", "K=3", "K=4", "K=5", "K=6"]

    storia = libro["Storia"]
    assert [storia.cell(r, 1).value for r in range(5, 10)] == [2, 3, 4, 5, 6]
    # Il nuovo cluster ha sempre numero K e il colore della palette dei dendrogrammi.
    assert [storia.cell(r, 6).value for r in range(5, 10)] == [2, 3, 4, 5, 6]
    assert storia.cell(5, 6).fill.fgColor.rgb.lower().endswith(PALETTE[1].lstrip("#").lower())

    foglio = libro["K=4"]
    assert foglio["A2"].value.startswith("K = 4: il cluster ")
    codici = [foglio.cell(r, 2).value for r in range(6, 6 + 20)]
    assert sorted(codici) == sorted(dati.valori["codice_alimento"])
    numeri = {foglio.cell(r, 1).value for r in range(6, 6 + 20)}
    assert numeri == {1, 2, 3, 4}
    # Riepilogo (colonna H numero, I alimenti): 4 cluster con numerosità che sommano a 20.
    assert [foglio.cell(r, 8).value for r in range(6, 10)] == [1, 2, 3, 4]
    assert sum(foglio.cell(r, 9).value for r in range(6, 10)) == 20


@pytest.mark.unit
def test_riepilogo_cluster_con_varianze(tmp_path):
    dati = _dati()
    storia = modulo.costruisci_storia(dati, 4)
    percorso = tmp_path / "x.xlsx"
    modulo.scrivi_excel(storia, dati, percorso)
    foglio = load_workbook(percorso)["K=4"]
    # Riepilogo da H: cluster, alimenti, 3 medie, 3 varianze, varianza totale, DS totale, origine.
    assert [foglio.cell(5, c).value for c in range(8, 19)] == [
        "Cluster", "Alimenti",
        "Media Proteine (g/100 g)", "Media Lipidi (g/100 g)", "Media Carboidrati disponibili (g/100 g)",
        "Varianza Proteine ((g/100 g)²)", "Varianza Lipidi ((g/100 g)²)",
        "Varianza Carboidrati disponibili ((g/100 g)²)",
        "Varianza totale intragruppo ((g/100 g)²)",
        "Deviazione standard totale intragruppo (g/100 g)",
        "Origine",
    ]
    assert foglio.cell(4, 8).value.startswith("Varianze di popolazione")
    voce = storia[-1]
    tabella = dati.valori.set_index("codice_alimento")
    pesata = 0.0
    for numero, cluster in enumerate(voce["composizione"], start=1):
        r = 5 + numero
        matrice = tabella.loc[cluster, list(MACRONUTRIENTI)].to_numpy(dtype=float)
        varianze = matrice.var(axis=0)  # ddof = 0, divisore n_k
        assert [foglio.cell(r, c).value for c in range(10, 13)] == pytest.approx(matrice.mean(axis=0))
        assert [foglio.cell(r, c).value for c in range(13, 16)] == pytest.approx(varianze)
        assert foglio.cell(r, 16).value == pytest.approx(varianze.sum())
        assert foglio.cell(r, 17).value == pytest.approx(np.sqrt(varianze.sum()))
        assert foglio.cell(r, 18).value  # origine sempre presente
        pesata += len(cluster) / len(dati.valori) * foglio.cell(r, 16).value
    assert pesata == pytest.approx(voce["varianza_intracluster"])


@pytest.mark.smoke
def test_csv_assente_genera_e_segnala(tmp_path):
    esito = modulo.genera_excel(_dati(), tmp_path, k_max=5)
    assert esito.verifica_csv == modulo.CSV_ASSENTE
    assert esito.percorso.is_file()


@pytest.mark.smoke
def test_csv_diverso_blocca_senza_scrivere(tmp_path):
    esegui_clustering(_dati(), tmp_path)
    altri = _dati()
    altri.valori.loc[0, "Lipidi (g)"] = 500.0  # cambia la gerarchia
    with pytest.raises(modulo.StoriaNonCoerenteError, match="composizioni diverse"):
        modulo.genera_excel(altri, tmp_path, k_max=6)
    assert not modulo.percorso_excel(tmp_path, 2, 6).exists()


@pytest.mark.unit
def test_k_max_predefinito_65():
    assert (modulo.K_MIN_PREDEFINITO, modulo.K_MAX_PREDEFINITO) == (2, 65)
    assert modulo.percorso_excel("c", 2, 65).name == "composizione_cluster_K2_K65_gerarchico.xlsx"


@pytest.mark.unit
def test_k_max_fuori_intervallo():
    with pytest.raises(ValueError):
        modulo.costruisci_storia(_dati(5), 6)
    with pytest.raises(ValueError):
        modulo.genera_excel(_dati(5), "non-usata", k_min=4, k_max=3)


@pytest.mark.smoke
def test_riga_di_comando(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_macronutrienti", lambda: _dati())
    assert modulo.main(["--cartella-metodo", str(tmp_path), "--k-max", "4"]) == 0
    uscita = capsys.readouterr().out
    assert "Excel generato" in uscita and "(4 fogli)" in uscita  # Storia + K=2..4
    assert "assente" in uscita
