"""Esegue in ordine tutte le analisi standardizzate dei macronutrienti.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.esegui_tutto

Ordine: PCA, gerarchico complete (+ Excel), k-means (+ Excel, controllo degli
alimenti con il gerarchico), confronto k-means vs gerarchico (controllo delle
partizioni con i due CSV appena scritti). I dati sono letti una volta sola.
"""

from __future__ import annotations

import sys

from analisi.macro.standardizzato import excel_gerarchico, excel_kmeans
from analisi.macro.standardizzato.caricamento import carica_macro_standardizzati
from analisi.macro.standardizzato.clustering_gerarchico import (
    CARTELLA_BASE_GERARCHICO,
    METODO_PREDEFINITO,
    esegui_clustering as esegui_gerarchico,
)
from analisi.macro.standardizzato.clustering_kmeans import (
    CARTELLA_KMEANS,
    CSV_GERARCHICO_PREDEFINITO,
    esegui_clustering as esegui_kmeans,
)
from analisi.macro.standardizzato.confronto import (
    CARTELLA_CONFRONTO,
    CSV_KMEANS_PREDEFINITO,
    esegui_confronto,
)
from analisi.macro.standardizzato.pca import CARTELLA_OUTPUT_PREDEFINITA as CARTELLA_PCA, esegui_analisi_pca


def main(argv=None) -> int:
    dati = carica_macro_standardizzati()
    print(f"Dati: {len(dati.codici)} alimenti, {len(dati.codici_esclusi)} esclusi per dati.")

    pca = esegui_analisi_pca(dati, CARTELLA_PCA)
    componenti = pca["risultati"]["componenti"]
    print(
        f"PCA: PC1 {componenti['PC1']['percentuale_varianza_spiegata']:.1f} %, "
        f"PC1+PC2 {componenti['PC2']['percentuale_varianza_cumulata']:.1f} %."
    )

    cartella_gerarchico = CARTELLA_BASE_GERARCHICO / METODO_PREDEFINITO
    esegui_gerarchico(dati, cartella_gerarchico, metodo=METODO_PREDEFINITO)
    esito = excel_gerarchico.genera_excel(dati, cartella_gerarchico, metodo=METODO_PREDEFINITO)
    print(f"Gerarchico {METODO_PREDEFINITO}: completato, Excel {esito.numero_fogli} fogli ({esito.verifica_csv}).")

    kmeans = esegui_kmeans(dati, CARTELLA_KMEANS, csv_gerarchico=CSV_GERARCHICO_PREDEFINITO)
    esito = excel_kmeans.genera_excel(dati, CARTELLA_KMEANS)
    print(
        f"K-means: completato, alimenti {kmeans['verifica_alimenti_gerarchico']} con il gerarchico, "
        f"Excel {esito.numero_fogli} fogli ({esito.verifica_csv})."
    )
    for avviso in kmeans["avvisi"]:
        print(f"ATTENZIONE: {avviso}")

    confronto = esegui_confronto(
        dati, CARTELLA_CONFRONTO, csv_kmeans=CSV_KMEANS_PREDEFINITO, csv_gerarchico=CSV_GERARCHICO_PREDEFINITO,
    )
    print(
        f"Confronto: ARI massimo {confronto['k_ari_massimo']['ari']:.3f} a K = {confronto['k_ari_massimo']['k']}, "
        f"verifiche {confronto['verifiche']}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
