"""Excel delle partizioni del clustering delle vitamine: struttura, valori, coerenza con il CSV."""

import numpy as np
import pytest
from openpyxl import load_workbook

from analisi.vitamine.caricamento import VITAMINE
from analisi.vitamine.clustering.gerarchico import excel_cluster as modulo
from analisi.vitamine.clustering.gerarchico.clustering_gerarchico import esegui_clustering
from analisi.vitamine.comune import standardizza_variabili


P = len(VITAMINE)
N = 14


@pytest.mark.smoke
def test_excel_generato_e_coerente_con_il_csv(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    esegui_clustering(dati, tmp_path)
    esito = modulo.genera_excel(dati, tmp_path, k_min=2, k_max=5)

    assert esito.verifica_csv == modulo.CSV_COINCIDE
    assert esito.percorso == tmp_path / "fusioni_clustering" / "composizione_cluster_K2_K5_gerarchico.xlsx"
    libro = load_workbook(esito.percorso)
    assert libro.sheetnames == ["Storia", "K=2", "K=3", "K=4", "K=5"]
    foglio = libro["K=4"]
    codici = [foglio.cell(r, 2).value for r in range(6, 6 + N)]
    assert sorted(codici) == sorted(dati.valori["codice_alimento"])
    assert {foglio.cell(r, 1).value for r in range(6, 6 + N)} == {1, 2, 3, 4}


@pytest.mark.unit
def test_fogli_k_con_valori_z_originali_e_riepilogo(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    storia, standardizzati = modulo.costruisci_storia(dati, 4)
    percorso = tmp_path / "x.xlsx"
    modulo.scrivi_excel(storia, dati, standardizzati, percorso)
    foglio = load_workbook(percorso)["K=4"]

    # Elenco: A cluster, B codice, C nome, D categoria, poi P colonne z e P originali.
    intestazioni = [foglio.cell(5, c).value for c in range(1, 5 + 2 * P)]
    assert intestazioni[:5] == ["Cluster", "Codice", "Nome alimento", "Categoria", "z Tiamina (mg)"]
    assert intestazioni[4 + P] == "Tiamina (mg/100 g)"
    assert intestazioni[4 + P + 3] == "Vitamina A retinolo equivalente (µg/100 g)"
    tabella = dati.valori.set_index("codice_alimento")
    codice = foglio.cell(6, 2).value
    i = dati.valori["codice_alimento"].tolist().index(codice)
    assert foglio.cell(6, 5).value == pytest.approx(standardizzati[i, 0])
    assert foglio.cell(6, 5 + P).value == pytest.approx(tabella.at[codice, "Tiamina (mg)"])

    # Riepilogo: cluster, alimenti, P medie z, P varianze z, varianza e DS totali, P medie originali, origine.
    inizio = 5 + 2 * P + 1
    assert foglio.cell(4, inizio).value.startswith("Medie e varianze sui valori standardizzati")
    assert foglio.cell(5, inizio + 2).value == "Media z Tiamina (mg)"
    assert foglio.cell(5, inizio + 2 + 2 * P).value == "Varianza totale intragruppo (z)"
    assert foglio.cell(5, inizio + 4 + 2 * P).value == "Media Tiamina (mg/100 g)"
    voce = storia[-1]
    codici = dati.valori["codice_alimento"].tolist()
    originali = dati.valori[list(VITAMINE)].to_numpy(dtype=float)
    pesata = 0.0
    for numero, cluster in enumerate(voce["composizione"], start=1):
        r = 5 + numero
        indici = [codici.index(c) for c in cluster]
        z = standardizzati[indici]
        varianze = z.var(axis=0)
        assert foglio.cell(r, inizio + 1).value == len(cluster)
        medie_z = [foglio.cell(r, inizio + 2 + j).value for j in range(P)]
        assert medie_z == pytest.approx(z.mean(axis=0))
        assert foglio.cell(r, inizio + 2 + 2 * P).value == pytest.approx(varianze.sum())
        assert foglio.cell(r, inizio + 3 + 2 * P).value == pytest.approx(np.sqrt(varianze.sum()))
        medie_originali = [foglio.cell(r, inizio + 4 + 2 * P + j).value for j in range(P)]
        assert medie_originali == pytest.approx(originali[indici].mean(axis=0))
        assert foglio.cell(r, inizio + 4 + 3 * P).value  # origine
        pesata += len(cluster) / N * foglio.cell(r, inizio + 2 + 2 * P).value
    assert pesata == pytest.approx(voce["varianza_intracluster"])


@pytest.mark.unit
def test_standardizzazione_uguale_a_quella_della_pca(dati_sintetici):
    dati = dati_sintetici()
    _, standardizzati = modulo.costruisci_storia(dati, 3)
    attesi, _, _ = standardizza_variabili(dati)
    assert standardizzati == pytest.approx(attesi)


@pytest.mark.smoke
def test_csv_assente_genera_e_segnala(tmp_path, dati_sintetici):
    esito = modulo.genera_excel(dati_sintetici(), tmp_path, k_max=4)
    assert esito.verifica_csv == modulo.CSV_ASSENTE
    assert esito.percorso.is_file()


@pytest.mark.smoke
def test_csv_diverso_blocca_senza_scrivere(tmp_path, dati_sintetici):
    esegui_clustering(dati_sintetici(), tmp_path)
    altri = dati_sintetici(seme=99)
    with pytest.raises(modulo.StoriaNonCoerenteError):
        modulo.genera_excel(altri, tmp_path, k_max=6)
    assert not modulo.percorso_excel(tmp_path, 2, 6).exists()


@pytest.mark.unit
def test_k_max_fuori_intervallo(dati_sintetici):
    with pytest.raises(ValueError, match="k_max"):
        modulo.costruisci_storia(dati_sintetici(), N + 1)


@pytest.mark.smoke
def test_riga_di_comando_genera_l_excel_di_entrambi_i_linkage(tmp_path, monkeypatch, capsys, dati_sintetici):
    dati = dati_sintetici()
    monkeypatch.setattr(modulo, "carica_vitamine", lambda: dati)
    for metodo in ("complete", "ward"):
        esegui_clustering(dati, tmp_path / metodo, metodo=metodo)
    assert modulo.main(["--tutti", "--k-max", "4", "--cartella-base", str(tmp_path)]) == 0
    for metodo in ("complete", "ward"):
        percorso = tmp_path / metodo / "fusioni_clustering" / "composizione_cluster_K2_K4_gerarchico.xlsx"
        assert load_workbook(percorso).sheetnames == ["Storia", "K=2", "K=3", "K=4"]
    uscita = capsys.readouterr().out
    assert uscita.count("Composizioni verificate rispetto a fusioni_clustering.csv.") == 2
    assert "Excel ward generato" in uscita
