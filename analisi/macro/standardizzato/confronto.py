"""Confronto tra k-means e gerarchico (complete) dei macronutrienti standardizzati, K = 2..65.

Usa ``esegui_confronto`` del confronto in grammi sugli stessi alimenti con le
colonne standardizzate ("Proteine (z)" ecc.): partizioni, verifiche con i CSV,
ARI, AMI, quota concordante, abbinamenti, Excel e grafici sono gli stessi, sui
valori standardizzati.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.confronto

Produce nella cartella di output (default
``data/analysis/macronutrienti/standardizzato/clustering_confronto``) gli stessi
file del confronto in grammi: i due Excel, ``grafici/ari_ami_per_k.png``,
``grafici/confronto_3d_K2_K16.html`` e ``riepilogo.json``.

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/standardizzato/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto import (
    CSV_ASSENTE,
    K_MAX_PREDEFINITO,
    K_MIN_PREDEFINITO,
    esegui_confronto as esegui_confronto_grammi,
)
from analisi.macro.standardizzato.caricamento import (
    CARTELLA_BASE_OUTPUT,
    METODO_STANDARDIZZAZIONE,
    DatiMacroStandardizzati,
    carica_macro_standardizzati,
)
from analisi.comune.statistiche import parametri_standardizzazione
from analisi.macro.standardizzato.clustering_kmeans import CARTELLA_KMEANS, CSV_GERARCHICO_PREDEFINITO
from analisi.macro.standardizzato.comune import NOTA_3D


CARTELLA_CONFRONTO = CARTELLA_BASE_OUTPUT / "clustering_confronto"
CSV_KMEANS_PREDEFINITO = CARTELLA_KMEANS / "partizioni_kmeans.csv"
DESCRIZIONE_VALORI = "valori standardizzati (z: media 0, deviazione standard 1)"


def esegui_confronto(
    dati: DatiMacroStandardizzati, cartella_output, *, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO,
    csv_kmeans=None, csv_gerarchico=None, **parametri_kmeans,
) -> dict:
    """Confronto sui valori standardizzati; restituisce il riepilogo scritto in ``riepilogo.json``."""
    return esegui_confronto_grammi(
        dati.come_dati_z(), cartella_output, k_min=k_min, k_max=k_max,
        csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico,
        descrizione_valori=DESCRIZIONE_VALORI, nota_3d=NOTA_3D,
        riepilogo_aggiuntivo={
            "standardizzato": True,
            "metodo_standardizzazione": METODO_STANDARDIZZAZIONE,
            "nutrienti": dati.variabili,
            "standardizzazione": parametri_standardizzazione(
                dati.variabili, dati.medie, dati.deviazioni_standard
            ),
        },
        **parametri_kmeans,
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_CONFRONTO,
        help="cartella dei risultati (default: data/analysis/macronutrienti/standardizzato/clustering_confronto)",
    )
    parser.add_argument("--csv-kmeans", type=Path, default=CSV_KMEANS_PREDEFINITO)
    parser.add_argument("--csv-gerarchico", type=Path, default=CSV_GERARCHICO_PREDEFINITO)
    argomenti = parser.parse_args(argv)

    riepilogo = esegui_confronto(
        carica_macro_standardizzati(), argomenti.cartella_output, k_min=argomenti.k_min,
        k_max=argomenti.k_max, csv_kmeans=argomenti.csv_kmeans, csv_gerarchico=argomenti.csv_gerarchico,
    )
    print(
        f"Confronto standardizzato completato (K = {riepilogo['k_minimo']}..{riepilogo['k_massimo']}, "
        f"{riepilogo['numero_alimenti_utilizzati']} alimenti). "
        f"ARI massimo {riepilogo['k_ari_massimo']['ari']:.3f} a K = {riepilogo['k_ari_massimo']['k']}; "
        f"AMI massimo {riepilogo['k_ami_massimo']['ami']:.3f} a K = {riepilogo['k_ami_massimo']['k']}. "
        f"Output in {argomenti.cartella_output}"
    )
    for nome, esito in riepilogo["verifiche"].items():
        if esito == CSV_ASSENTE:
            print(f"ATTENZIONE: {nome} assente, confronto con le partizioni salvate non eseguito.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
