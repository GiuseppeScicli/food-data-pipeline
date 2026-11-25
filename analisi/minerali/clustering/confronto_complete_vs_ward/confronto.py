"""Confronto tra le partizioni gerarchiche complete e ward dei minerali con ARI e AMI per K = 2..65.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto
    python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto --k-min 2 --k-max 65 --cartella-output <dir>

Il procedimento è quello comune di ``analisi.comune.confronto_linkage`` (lo
stesso degli aminoacidi): ARI, AMI, quota concordante, contingenze, abbinamento
ungherese e Jaccard, con le partizioni dei due linkage ricalcolate dalle
funzioni dell'Excel del clustering dei minerali e verificate contro
``fusioni_clustering.csv`` di ciascun metodo, se esiste. Questo modulo prepara
i dati dei minerali e i testi (``PROFILO``).

Produce nella cartella di output (default ``data/analysis/minerali/clustering_confronto``):

- ``confronto_complete_ward_K{min}_K{max}.xlsx``: ARI e AMI per K, matrici ARI e
  AMI, tabelle di contingenza, metadati;
- ``grafici/ari_ami_per_k.png``: ARI e AMI al variare di K;
- ``abbinamenti_cluster_K{min}_K{max}.xlsx``: cluster abbinati uno accanto
  all'altro, con le medie in mg;
- ``grafici/confronto_3d_K{min}_K{max3d}.html``: pagina 3D (assi PC1–PC3 della
  PCA dei minerali) con barra laterale, solo fino a K = 16;
- ``riepilogo.json``: parametri, verifiche, indici per K, stato finale.

Le scelte statistiche sono descritte in docs/analisi_minerali/confronto_complete_ward/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from analisi.comune.confronto_linkage import esecuzione
from analisi.comune.confronto_linkage.esecuzione import (
    CONTROLLO_NON_RICHIESTO,
    CSV_ASSENTE,
    K_MAX_3D,
    ProfiloConfronto,
    k_max_3d,
    stampa_esito,
)
from analisi.comune.confronto_linkage.grafici_interattivi import EtichetteGrafico3D
from analisi.comune.confronto_linkage.stati import METODO_COLONNE, METODO_RIGHE
from analisi.minerali.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    percorsi_output as percorsi_gerarchico,
)
from analisi.minerali.clustering.gerarchico.excel_cluster import (
    K_MAX_PREDEFINITO as K_MAX_EXCEL,
    K_MIN_PREDEFINITO as K_MIN_EXCEL,
    costruisci_storia,
)
from analisi.minerali.pca.caricamento import DatiPCAMinerali, carica_dati_pca_minerali


__all__ = [
    "CONTROLLO_NON_RICHIESTO",
    "CSV_ASSENTE",
    "K_MAX_3D",
    "PROFILO",
    "esegui_confronto",
    "k_max_3d",
    "main",
    "partizioni_per_k",
    "percorsi_output",
]

RADICE_PROGETTO = Path(__file__).resolve().parents[4]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "minerali" / "clustering_confronto"
CSV_PREDEFINITI = {
    metodo: percorsi_gerarchico(CARTELLA_GERARCHICO / metodo)["csv_fusioni"]
    for metodo in (METODO_RIGHE, METODO_COLONNE)
}

K_MIN_PREDEFINITO = K_MIN_EXCEL
K_MAX_PREDEFINITO = K_MAX_EXCEL
TITOLO_GRAFICO = "Accordo tra linkage complete e ward (minerali standardizzati) al variare di K"

PROFILO = ProfiloConfronto(
    descrizione_dati="cinque minerali standardizzati, distanza euclidea, stessi alimenti della PCA dei minerali",
    variabili_standardizzate="minerali standardizzati",
    nome_elenco_variabili="Minerali",
    titolo_grafico=TITOLO_GRAFICO,
    nota_grafico_3d="punteggi PC1–PC3 della PCA dei minerali standardizzati, ricalcolati sugli stessi alimenti",
    unita="mg per 100 g",
    etichetta=lambda minerale: minerale.replace(" (mg)", " (mg/100 g)"),
    testi_3d=EtichetteGrafico3D(
        nome_dati="minerali",
        titolo_scheda="Confronto 3D dei cluster dei minerali",
        descrizione_assi="prime tre componenti principali dei cinque minerali standardizzati",
        unita="mg per 100 g",
    ),
)


def percorsi_output(cartella, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO) -> dict[str, Path]:
    return esecuzione.percorsi_output(cartella, k_min, k_max)


def _costruttore(dati: DatiPCAMinerali):
    # ``costruisci_storia`` è letto qui a ogni chiamata, così i test possono sostituirlo.
    return lambda k_max, metodo: costruisci_storia(dati, k_max, metodo=metodo)[0]


def partizioni_per_k(dati: DatiPCAMinerali, k_min, k_max, *, csv_per_metodo=None):
    """Etichette complete e ward per K = k_min..k_max ed esiti delle verifiche sui CSV."""
    return esecuzione.partizioni_per_k(
        dati.valori["codice_alimento"].astype(str).tolist(), _costruttore(dati), k_min, k_max,
        csv_per_metodo=csv_per_metodo,
    )


def esegui_confronto(
    dati: DatiPCAMinerali, cartella_output, *, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO,
    csv_per_metodo=None,
) -> dict:
    """Esegue il confronto sui minerali e salva i due Excel, i due grafici e il riepilogo."""
    return esecuzione.esegui_confronto(
        codici=dati.valori["codice_alimento"].astype(str).tolist(),
        nomi=dati.valori["nome_alimento"].tolist(),
        variabili=dati.minerali,
        valori=dati.valori[dati.minerali].to_numpy(dtype=float),
        costruisci_storia=_costruttore(dati),
        profilo=PROFILO,
        cartella_output=cartella_output, k_min=k_min, k_max=k_max, csv_per_metodo=csv_per_metodo,
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella dei risultati (default: data/analysis/minerali/clustering_confronto)",
    )
    for metodo in (METODO_RIGHE, METODO_COLONNE):
        parser.add_argument(
            f"--csv-{metodo}", type=Path, default=CSV_PREDEFINITI[metodo],
            help=f"fusioni_clustering.csv del linkage {metodo} per il controllo delle partizioni",
        )
    argomenti = parser.parse_args(argv)
    csv_per_metodo = {metodo: getattr(argomenti, f"csv_{metodo}") for metodo in (METODO_RIGHE, METODO_COLONNE)}

    riepilogo = esegui_confronto(
        carica_dati_pca_minerali(), argomenti.cartella_output, k_min=argomenti.k_min,
        k_max=argomenti.k_max, csv_per_metodo=csv_per_metodo,
    )
    stampa_esito(riepilogo, argomenti.cartella_output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
