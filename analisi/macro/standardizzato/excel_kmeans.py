"""Excel di sola visualizzazione delle partizioni k-means standardizzate da K = 2 a K = 65.

Stessa struttura dell'Excel del k-means in grammi (foglio "Riepilogo" e un
foglio per K, stessi colori e numerazione del CSV e del grafico 3D), con i
valori standardizzati usati nel clustering e le medie in grammi.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.excel_kmeans

Prima di scrivere il file verifica composizione e numerazione delle partizioni
e che coincidano con ``partizioni_kmeans.csv`` della stessa cartella, se esiste.
Il file è salvato in ``<cartella>/partizioni/composizione_cluster_K{min}_K{max}_kmeans.xlsx``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import Workbook

from analisi.macro.clustering.gerarchico.excel_cluster import FONT_TITOLO, _numero
from analisi.macro.clustering.kmeans import excel_cluster as excel_grammi
from analisi.macro.clustering.kmeans.calcolo import K_MAX_EXCEL, K_MIN_EXCEL, N_INIT, RANDOM_STATE
from analisi.macro.clustering.kmeans.clustering_kmeans import percorsi_output
from analisi.macro.clustering.kmeans.excel_cluster import (
    CSV_ASSENTE,
    EsitoExcel,
    _foglio_riepilogo,
    _testo_origine,
    percorso_excel,
    verifica_con_csv,
    verifica_partizioni,
)
from analisi.macro.standardizzato.caricamento import DatiMacroStandardizzati, carica_macro_standardizzati
from analisi.macro.standardizzato.clustering_kmeans import CARTELLA_KMEANS
from analisi.macro.standardizzato.excel import scrivi_partizione


def costruisci_partizioni(
    dati: DatiMacroStandardizzati, k_max, *, n_init=N_INIT, random_state=RANDOM_STATE,
) -> list[dict]:
    """Ricalcola il k-means fino a ``k_max`` sui valori standardizzati (stessi parametri del CSV)."""
    return excel_grammi.costruisci_partizioni(
        dati.come_dati_z(), k_max, n_init=n_init, random_state=random_state,
    )


def _foglio_k(libro, voce, precedente, dati: DatiMacroStandardizzati):
    k = voce["numero_cluster"]
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione k-means in {k} cluster (valori standardizzati)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        f"Rispetto a K = {k - 1}: {voce['alimenti_che_cambiano_cluster']} alimenti cambiano "
        f"numero di cluster; il cluster {k} è il nuovo."
    )
    w_prima = precedente["varianza_intracluster"]
    foglio["A3"] = (
        f"Varianza intracluster W (valori standardizzati): da {_numero(w_prima)} a "
        f"{_numero(voce['varianza_intracluster'])} (riduzione "
        f"{_numero(w_prima - voce['varianza_intracluster'])}); "
        f"R² = {voce['r2']:.3f}".replace(".", ",") + "."
    )
    composizione_precedente = [set(c) for c in precedente["composizione_cluster"]]
    origini = []
    for numero, cluster in enumerate(voce["composizione_cluster"], start=1):
        invariato = numero < k and set(cluster) == composizione_precedente[numero - 1]
        origini.append(_testo_origine(numero, k, voce["origine_cluster"][numero - 1], invariato))
    scrivi_partizione(foglio, voce["composizione_cluster"], origini, dati, larghezza_origine=60)


def scrivi_excel(voci, dati: DatiMacroStandardizzati, percorso, *, k_min=K_MIN_EXCEL) -> int:
    """Scrive il foglio Riepilogo e un foglio per ogni K >= k_min; ``voci`` deve partire da K = 1."""
    per_k = {voce["numero_cluster"]: voce for voce in voci}
    coppie = [(voce, per_k[voce["numero_cluster"] - 1]) for voce in voci
              if voce["numero_cluster"] >= max(k_min, 2)]
    if not coppie:
        raise ValueError("Nessuna partizione da scrivere.")
    libro = Workbook()
    _foglio_riepilogo(libro, coppie)
    for voce, precedente in coppie:
        _foglio_k(libro, voce, precedente, dati)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)


def genera_excel(
    dati: DatiMacroStandardizzati, cartella, *, k_min=K_MIN_EXCEL, k_max=K_MAX_EXCEL,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    voci = costruisci_partizioni(dati, k_max, n_init=n_init, random_state=random_state)
    verifica_partizioni(voci, dati.codici)
    esito_csv = verifica_con_csv(voci, percorsi_output(cartella)["csv_partizioni"])
    percorso = percorso_excel(cartella, k_min, k_max)
    numero_fogli = scrivi_excel(voci, dati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_EXCEL)
    parser.add_argument("--k-max", type=int, default=K_MAX_EXCEL)
    parser.add_argument(
        "--cartella", type=Path, default=CARTELLA_KMEANS,
        help="cartella dei risultati (default: data/analysis/macronutrienti/standardizzato/clustering_kmeans)",
    )
    argomenti = parser.parse_args(argv)

    esito = genera_excel(
        carica_macro_standardizzati(), argomenti.cartella, k_min=argomenti.k_min, k_max=argomenti.k_max,
    )
    print(f"Excel generato: {esito.percorso} ({esito.numero_fogli} fogli).")
    if esito.verifica_csv == CSV_ASSENTE:
        print("ATTENZIONE: partizioni_kmeans.csv assente, confronto con il CSV non eseguito.")
    else:
        print("Composizioni verificate rispetto a partizioni_kmeans.csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
