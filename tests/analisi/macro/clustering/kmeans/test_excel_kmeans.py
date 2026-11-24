"""Verifiche delle partizioni ed Excel del k-means, su dati sintetici."""

import copy

import numpy as np
import pytest
from openpyxl import load_workbook

from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.macro.clustering.kmeans import excel_cluster as modulo
from analisi.macro.clustering.kmeans.clustering_kmeans import esegui_clustering


@pytest.fixture
def voci(dati, monkeypatch):
    monkeypatch.setattr(modulo, "partizioni_kmeans", _partizioni_veloci)
    return modulo.costruisci_partizioni(dati, 5)


def _partizioni_veloci(valori, codici, k_max, **_parametri):
    from analisi.macro.clustering.kmeans.calcolo import partizioni_kmeans
    return partizioni_kmeans(valori, codici, k_max, n_init=3)


@pytest.mark.unit
def test_partizioni_valide_superano_la_verifica(voci, dati):
    modulo.verifica_partizioni(voci, dati.valori["codice_alimento"].tolist())


@pytest.mark.unit
@pytest.mark.parametrize(
    "guasto, messaggio",
    [
        (lambda v: v[2]["composizione_cluster"][0].append(v[2]["composizione_cluster"][1][0]),
         "un solo cluster"),
        (lambda v: v[2]["composizione_cluster"].pop(), "attesi 3 cluster"),
        (lambda v: v[3]["composizione_cluster"].reverse(), "numerazione"),
    ],
)
def test_partizioni_non_coerenti_sono_rifiutate(voci, dati, guasto, messaggio):
    rotte = copy.deepcopy(voci)
    guasto(rotte)
    with pytest.raises(modulo.PartizioniNonCoerentiError, match=messaggio):
        modulo.verifica_partizioni(rotte, dati.valori["codice_alimento"].tolist())


@pytest.mark.unit
def test_excel_struttura_fogli_e_colori(voci, dati, tmp_path):
    percorso = tmp_path / "x.xlsx"
    assert modulo.scrivi_excel(voci, dati, percorso, k_min=2) == 5  # Riepilogo + K = 2..5
    libro = load_workbook(percorso)
    assert libro.sheetnames == ["Riepilogo", "K=2", "K=3", "K=4", "K=5"]

    riepilogo = libro["Riepilogo"]
    assert [c.value for c in riepilogo[4]] == ["K", "W prima", "W dopo", "Riduzione di W", "R²"]
    assert [riepilogo.cell(r, 1).value for r in range(5, 9)] == [2, 3, 4, 5]
    for r, voce in zip(range(5, 9), voci[1:]):
        prima = voci[voce["numero_cluster"] - 2]["varianza_intracluster"]
        assert riepilogo.cell(r, 2).value == pytest.approx(prima)
        assert riepilogo.cell(r, 3).value == pytest.approx(voce["varianza_intracluster"])
        assert riepilogo.cell(r, 4).value == pytest.approx(prima - voce["varianza_intracluster"])
        assert riepilogo.cell(r, 5).value == pytest.approx(voce["r2"])

    foglio = libro["K=3"]
    assert [c.value for c in foglio[5]][:6] == [
        "Cluster", "Codice", "Nome alimento",
        "Proteine (g/100 g)", "Lipidi (g/100 g)", "Carboidrati disponibili (g/100 g)",
    ]
    codici = [foglio.cell(r, 2).value for r in range(6, 6 + len(dati.valori))]
    assert sorted(codici) == sorted(dati.valori["codice_alimento"])
    cella = foglio.cell(6, 1)
    assert cella.value == 1 and cella.fill.fgColor.rgb.lower().endswith(PALETTE[0].lstrip("#").lower())
    # Riepilogo da H: cluster, alimenti, 3 medie, 3 varianze, varianza e DS totali, origine (R).
    assert foglio.cell(5, 16).value == "Varianza totale intragruppo ((g/100 g)²)"
    assert foglio.cell(5, 17).value == "Deviazione standard totale intragruppo (g/100 g)"
    origini = [foglio.cell(r, 18).value for r in range(6, 9)]
    assert origini[2].startswith("nuovo, in prevalenza dal cluster")

    tabella = dati.valori.set_index("codice_alimento")
    nutrienti = [c for c in dati.valori.columns if c not in ("codice_alimento", "nome_alimento")]
    voce = voci[2]
    pesata = 0.0
    for numero, cluster in enumerate(voce["composizione_cluster"], start=1):
        r = 5 + numero
        matrice = tabella.loc[cluster, nutrienti].to_numpy(dtype=float)
        varianze = matrice.var(axis=0)
        assert [foglio.cell(r, c).value for c in range(13, 16)] == pytest.approx(varianze)
        assert foglio.cell(r, 16).value == pytest.approx(varianze.sum())
        assert foglio.cell(r, 17).value == pytest.approx(np.sqrt(varianze.sum()))
        pesata += len(cluster) / len(dati.valori) * foglio.cell(r, 16).value
    assert pesata == pytest.approx(voce["varianza_intracluster"])


@pytest.mark.integration
def test_genera_excel_coincide_con_il_csv_e_rileva_differenze(dati, tmp_path):
    # Il CSV arriva a K = 8, l'Excel solo a K = 5: si confrontano le righe 1..5.
    esegui_clustering(dati, tmp_path, k_max=8, n_init=3)
    esito = modulo.genera_excel(dati, tmp_path, k_min=2, k_max=5, n_init=3)
    assert esito.verifica_csv == modulo.CSV_COINCIDE
    assert esito.numero_fogli == 5
    assert esito.percorso == tmp_path / "partizioni" / "composizione_cluster_K2_K5_kmeans.xlsx"

    csv = tmp_path / "partizioni_kmeans.csv"
    testo = csv.read_text(encoding="utf-8").replace("'000000', ", "", 1)
    csv.write_text(testo, encoding="utf-8")
    with pytest.raises(modulo.PartizioniNonCoerentiError, match="composizioni diverse"):
        modulo.genera_excel(dati, tmp_path, k_min=2, k_max=5, n_init=3)


@pytest.mark.unit
def test_csv_assente_segnalato(voci, tmp_path):
    assert modulo.verifica_con_csv(voci, tmp_path / "manca.csv") == modulo.CSV_ASSENTE


@pytest.mark.smoke
def test_riga_di_comando(dati, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_macronutrienti", lambda: dati)
    monkeypatch.setattr(modulo, "partizioni_kmeans", _partizioni_veloci)
    assert modulo.main(["--cartella", str(tmp_path), "--k-max", "4"]) == 0
    assert (tmp_path / "partizioni" / "composizione_cluster_K2_K4_kmeans.xlsx").is_file()
    assert "partizioni_kmeans.csv assente" in capsys.readouterr().out
