"""Calcoli del k-means semantico: normalizzazione, partizioni e indicatori per cluster."""

import numpy as np
import pytest

from analisi.semantica.clustering_kmeans.calcolo import indicatori_partizione, partizioni_kmeans_chiavi


pytestmark = pytest.mark.unit


def _nomi(composizione, dati):
    nomi = dati.nomi_per_etichetta
    return sorted(sorted(nomi[e] for e in cluster) for cluster in composizione)


def test_con_tre_cluster_ritrova_i_gruppi(dati_chiavi, gruppi_chiavi):
    voci, supporto = partizioni_kmeans_chiavi(dati_chiavi.vettori, dati_chiavi.etichette, 5, n_init=10)

    assert [v["numero_cluster"] for v in voci] == [1, 2, 3, 4, 5]
    assert supporto["numero_cluster"] == 6
    assert _nomi(voci[2]["composizione_cluster"], dati_chiavi) == gruppi_chiavi
    assert voci[2]["r2"] > 0.95
    for voce in voci:
        assert voce["varianza_intracluster"] + voce["varianza_tra_cluster"] == pytest.approx(voce["varianza_totale"])


def test_vettori_non_normalizzati_danno_lo_stesso_risultato(fabbrica_chiavi):
    # Il k-means lavora sempre su vettori a norma 1: la scala delle righe non conta.
    unitari = fabbrica_chiavi()
    scalati = fabbrica_chiavi()
    scalati.vettori = scalati.vettori * np.linspace(0.5, 3.0, len(scalati.vettori))[:, None]

    voci_a, _ = partizioni_kmeans_chiavi(unitari.vettori, unitari.etichette, 4, n_init=10)
    voci_b, _ = partizioni_kmeans_chiavi(scalati.vettori, scalati.etichette, 4, n_init=10)

    for a, b in zip(voci_a, voci_b):
        assert a["composizione_cluster"] == b["composizione_cluster"]
        assert a["varianza_intracluster"] == pytest.approx(b["varianza_intracluster"])


def test_w_dipende_solo_dalle_similarita_coseno(dati_chiavi):
    # Per vettori a norma 1: Σ_C ||x − c||² = (1/n_C) Σ_i Σ_j (1 − cos_ij); W = somma su C / n.
    voci, _ = partizioni_kmeans_chiavi(dati_chiavi.vettori, dati_chiavi.etichette, 4, n_init=10)
    posizione = {e: i for i, e in enumerate(dati_chiavi.etichette)}
    similarita = dati_chiavi.vettori @ dati_chiavi.vettori.T
    n = len(dati_chiavi.etichette)
    for voce in voci:
        somma = 0.0
        for cluster in voce["composizione_cluster"]:
            righe = [posizione[e] for e in cluster]
            somma += (1 - similarita[np.ix_(righe, righe)]).sum() / len(righe)
        assert voce["varianza_intracluster"] == pytest.approx(somma / n)


def test_etichette_conservate_nelle_composizioni(dati_chiavi):
    voci, _ = partizioni_kmeans_chiavi(dati_chiavi.vettori, dati_chiavi.etichette, 3, n_init=5)
    for voce in voci:
        assert sorted(e for c in voce["composizione_cluster"] for e in c) == sorted(dati_chiavi.etichette)


def test_k_max_non_inferiore_al_numero_di_chiavi_rifiutato(dati_chiavi):
    with pytest.raises(ValueError, match="k_max"):
        partizioni_kmeans_chiavi(dati_chiavi.vettori, dati_chiavi.etichette, len(dati_chiavi.etichette))


def test_vettore_nullo_rifiutato(dati_chiavi):
    dati_chiavi.vettori[0] = 0.0
    with pytest.raises(ValueError, match="righe nulle"):
        partizioni_kmeans_chiavi(dati_chiavi.vettori, dati_chiavi.etichette, 3)


def test_indicatori_partizione(dati_chiavi):
    nomi = dati_chiavi.nomi_per_etichetta
    per_nome = {v: k for k, v in nomi.items()}
    composizione = [
        [per_nome[n] for n in ("Cernia", "Orata", "Spigola", "Trota")],
        [per_nome[n] for n in ("Arancia", "Bergamotto", "Limone", "Pompelmo", "Brie")],
        [per_nome[n] for n in ("Fontina", "Gorgonzola", "Taleggio")],
    ]
    indicatori = indicatori_partizione(composizione, dati_chiavi)

    assert [c["cluster"] for c in indicatori] == [1, 2, 3]
    assert [c["numerosita"] for c in indicatori] == [4, 5, 3]
    assert [c["numero_alimenti"] for c in indicatori] == [6, 5, 3]
    assert indicatori[0]["rappresentante"] in {"Cernia", "Orata", "Spigola", "Trota"}
    # Il cluster che mescola agrumi e un formaggio è meno coeso degli altri.
    assert indicatori[1]["similarita_media"] < min(indicatori[0]["similarita_media"], indicatori[2]["similarita_media"])
    assert indicatori[1]["varianza_totale"] > indicatori[0]["varianza_totale"]
