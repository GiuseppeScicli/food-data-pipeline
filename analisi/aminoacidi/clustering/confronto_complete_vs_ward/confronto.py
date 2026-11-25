"""Confronto tra le partizioni gerarchiche complete e ward degli aminoacidi essenziali con ARI e AMI per K = 2..65.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.aminoacidi.clustering.confronto_complete_vs_ward.confronto
    python -m analisi.aminoacidi.clustering.confronto_complete_vs_ward.confronto --k-min 2 --k-max 65 --cartella-output <dir>

Il procedimento è quello comune di ``analisi.comune.confronto_linkage`` (lo
stesso dei minerali): ARI, AMI, quota concordante, contingenze, abbinamento
ungherese e Jaccard, con le partizioni dei due linkage ricalcolate dalle
funzioni dell'Excel del clustering degli aminoacidi e verificate contro
``fusioni_clustering.csv`` di ciascun metodo, se esiste. Questo modulo prepara
i dati degli aminoacidi e i testi (``PROFILO``).

Produce nella cartella di output (default ``data/analysis/aminoacidi/clustering_confronto``):

- ``confronto_complete_ward_K{min}_K{max}.xlsx``: ARI e AMI per K, matrici ARI e
  AMI, tabelle di contingenza, metadati;
- ``grafici/ari_ami_per_k.png``: ARI e AMI al variare di K;
- ``abbinamenti_cluster_K{min}_K{max}.xlsx``: cluster abbinati uno accanto
  all'altro, con le medie in g per 100 g di proteine;
- ``grafici/confronto_3d_K{min}_K{max3d}.html``: pagina 3D (assi PC1–PC3 della
  PCA degli aminoacidi) con barra laterale, solo fino a K = 16;
- ``riepilogo.json``: parametri, verifiche, indici per K, stato finale.

Le scelte statistiche sono descritte in docs/analisi_aminoacidi/confronto_complete_ward/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from analisi.aminoacidi.caricamento import DatiAminoacidi, carica_aminoacidi
from analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    percorsi_output as percorsi_gerarchico,
)
from analisi.aminoacidi.clustering.gerarchico.excel_cluster import (
    K_MAX_PREDEFINITO as K_MAX_EXCEL,
    K_MIN_PREDEFINITO as K_MIN_EXCEL,
    costruisci_storia,
)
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
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "aminoacidi" / "clustering_confronto"
CSV_PREDEFINITI = {
    metodo: percorsi_gerarchico(CARTELLA_GERARCHICO / metodo)["csv_fusioni"]
    for metodo in (METODO_RIGHE, METODO_COLONNE)
}

K_MIN_PREDEFINITO = K_MIN_EXCEL
K_MAX_PREDEFINITO = K_MAX_EXCEL
TITOLO_GRAFICO = "Accordo tra linkage complete e ward (aminoacidi essenziali standardizzati) al variare di K"

PROFILO = ProfiloConfronto(
    descrizione_dati=(
        "nove variabili di aminoacidi essenziali standardizzate, distanza euclidea, "
        "stessi alimenti della PCA degli aminoacidi"
    ),
    variabili_standardizzate="aminoacidi essenziali standardizzati",
    nome_elenco_variabili="Variabili",
    titolo_grafico=TITOLO_GRAFICO,
    nota_grafico_3d=(
        "punteggi PC1–PC3 della PCA degli aminoacidi essenziali standardizzati, "
        "ricalcolati sugli stessi alimenti"
    ),
    unita="g per 100 g di proteine",
    etichetta=lambda variabile: f"{variabile} (g/100 g prot.)",
    testi_3d=EtichetteGrafico3D(
        nome_dati="aminoacidi essenziali",
        titolo_scheda="Confronto 3D dei cluster degli aminoacidi essenziali",
        descrizione_assi="prime tre componenti principali delle nove variabili di aminoacidi standardizzate",
        unita="g per 100 g di proteine",
    ),
)


def percorsi_output(cartella, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO) -> dict[str, Path]:
    return esecuzione.percorsi_output(cartella, k_min, k_max)


def _costruttore(dati: DatiAminoacidi):
    # ``costruisci_storia`` è letto qui a ogni chiamata, così i test possono sostituirlo.
    return lambda k_max, metodo: costruisci_storia(dati, k_max, metodo=metodo)[0]


def partizioni_per_k(dati: DatiAminoacidi, k_min, k_max, *, csv_per_metodo=None):
    """Etichette complete e ward per K = k_min..k_max ed esiti delle verifiche sui CSV."""
    return esecuzione.partizioni_per_k(
        dati.valori["codice_alimento"].astype(str).tolist(), _costruttore(dati), k_min, k_max,
        csv_per_metodo=csv_per_metodo,
    )


def esegui_confronto(
    dati: DatiAminoacidi, cartella_output, *, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO,
    csv_per_metodo=None,
) -> dict:
    """Esegue il confronto sugli aminoacidi e salva i due Excel, i due grafici e il riepilogo."""
    return esecuzione.esegui_confronto(
        codici=dati.valori["codice_alimento"].astype(str).tolist(),
        nomi=dati.valori["nome_alimento"].tolist(),
        variabili=dati.variabili,
        valori=dati.valori[dati.variabili].to_numpy(dtype=float),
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
        help="cartella dei risultati (default: data/analysis/aminoacidi/clustering_confronto)",
    )
    for metodo in (METODO_RIGHE, METODO_COLONNE):
        parser.add_argument(
            f"--csv-{metodo}", type=Path, default=CSV_PREDEFINITI[metodo],
            help=f"fusioni_clustering.csv del linkage {metodo} per il controllo delle partizioni",
        )
    argomenti = parser.parse_args(argv)
    csv_per_metodo = {metodo: getattr(argomenti, f"csv_{metodo}") for metodo in (METODO_RIGHE, METODO_COLONNE)}

    riepilogo = esegui_confronto(
        carica_aminoacidi(), argomenti.cartella_output, k_min=argomenti.k_min,
        k_max=argomenti.k_max, csv_per_metodo=csv_per_metodo,
    )
    stampa_esito(riepilogo, argomenti.cartella_output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
