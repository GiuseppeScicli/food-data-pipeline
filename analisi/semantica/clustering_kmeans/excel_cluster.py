"""Excel di sola visualizzazione delle partizioni k-means delle chiavi da K = 2 a K = 65.

Il file è generato solo da questo modulo e sovrascritto a ogni esecuzione: non va
modificato a mano. Struttura e colori sono quelli dell'Excel del k-means dei
macronutrienti (foglio "Riepilogo" e un foglio per K); il riepilogo di ogni
cluster è quello dell'Excel del gerarchico semantico: chiavi, alimenti, varianza
e deviazione standard intragruppo, similarità coseno media e chiave rappresentativa.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.semantica.clustering_kmeans.excel_cluster
    python -m analisi.semantica.clustering_kmeans.excel_cluster --k-min 2 --k-max 30

Prima di scrivere il file verifica che:
- a ogni K ci siano K cluster non vuoti e ogni chiave compaia in un solo cluster;
- la numerazione rispetti la regola (abbinamento ai cluster di K − 1 per massima
  sovrapposizione, cluster nuovo con il numero K);
- le composizioni coincidano con ``partizioni_kmeans.csv`` della stessa cartella,
  se esiste (altrimenti il file viene generato e la mancanza segnalata).

Il file è salvato in ``<cartella>/partizioni/composizione_cluster_K{min}_K{max}_kmeans.xlsx``.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.macro.clustering.kmeans.calcolo import K_MAX_EXCEL, K_MIN_EXCEL, N_INIT, RANDOM_STATE
from analisi.macro.clustering.kmeans.excel_cluster import (
    CSV_ASSENTE,
    CSV_COINCIDE,
    SOTTOCARTELLA,
    PartizioniNonCoerentiError,
    verifica_con_csv,
    verifica_partizioni,
)
from analisi.semantica.clustering_gerarchico.caricamento import DatiEmbeddingChiavi, carica_embedding_chiavi
from analisi.semantica.clustering_gerarchico.excel_cluster import (
    FONT_TITOLO,
    NOTA_RIEPILOGO,
    TITOLI_RIEPILOGO,
    _cella_cluster,
    _intestazione,
    _larghezze,
    _numero,
)
from analisi.semantica.clustering_kmeans.calcolo import indicatori_partizione, partizioni_kmeans_chiavi
from analisi.semantica.clustering_kmeans.clustering_kmeans import CARTELLA_BASE_OUTPUT, percorsi_output
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO


__all__ = [
    "CSV_ASSENTE",
    "CSV_COINCIDE",
    "EsitoExcel",
    "PartizioniNonCoerentiError",
    "costruisci_partizioni",
    "genera_excel",
    "percorso_excel",
    "verifica_con_csv",
    "verifica_partizioni",
]


@dataclass
class EsitoExcel:
    percorso: Path
    verifica_csv: str
    numero_fogli: int


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / SOTTOCARTELLA / f"composizione_cluster_K{k_min}_K{k_max}_kmeans.xlsx"


def costruisci_partizioni(
    dati: DatiEmbeddingChiavi, k_max, *, n_init=N_INIT, random_state=RANDOM_STATE,
) -> list[dict]:
    """Ricalcola il k-means delle chiavi fino a ``k_max`` con i parametri dello script principale.

    La numerazione di ogni K dipende solo dai K precedenti, quindi coincide con
    quella del CSV calcolato fino a 65.
    """
    massimo = min(len(PALETTE), len(dati.etichette) - 1)
    if not 2 <= k_max <= massimo:
        raise ValueError(f"k_max deve essere tra 2 e {massimo} (numero di colori e chiavi − 1).")
    voci, _ = partizioni_kmeans_chiavi(
        dati.vettori, dati.etichette, k_max, n_init=n_init, random_state=random_state,
    )
    return voci


def _foglio_riepilogo(libro, coppie):
    foglio = libro.active
    foglio.title = "Riepilogo"
    foglio["A1"] = "Riepilogo delle partizioni k-means delle chiavi"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "K-means euclideo su embedding a norma 1. W prima: varianza intracluster con K − 1 "
        "cluster; W dopo: con K cluster. File generato dal codice: non modificare a mano."
    )
    _intestazione(foglio, 4, 1, ["K", "W prima", "W dopo", "Riduzione di W", "R²", "Chiavi che cambiano cluster"])
    for riga, (voce, precedente) in enumerate(coppie, start=5):
        foglio.cell(riga, 1, voce["numero_cluster"])
        w_prima = precedente["varianza_intracluster"]
        for colonna, valore in [
            (2, w_prima), (3, voce["varianza_intracluster"]),
            (4, w_prima - voce["varianza_intracluster"]), (5, voce["r2"]),
        ]:
            foglio.cell(riga, colonna, valore).number_format = "0.000"
        foglio.cell(riga, 6, voce["alimenti_che_cambiano_cluster"])
    foglio.freeze_panes = "A5"
    _larghezze(foglio, {get_column_letter(i): 14 for i in range(1, 7)})


def testo_origine(numero, k, origine, invariato) -> str:
    """Provenienza di un cluster rispetto alla partizione in K − 1 cluster."""
    precedente, comuni, numerosita = origine
    if invariato:
        return f"invariato (cluster {precedente} di K = {k - 1})"
    testo = f"in prevalenza dal cluster {precedente} di K = {k - 1} ({comuni} su {numerosita} chiavi)"
    return f"nuovo, {testo}" if numero == k else testo


def _foglio_k(libro, voce, precedente, dati: DatiEmbeddingChiavi):
    k = voce["numero_cluster"]
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione k-means delle chiavi in {k} cluster"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        f"Rispetto a K = {k - 1}: {voce['alimenti_che_cambiano_cluster']} chiavi cambiano "
        f"numero di cluster; il cluster {k} è il nuovo."
    )
    w_prima = precedente["varianza_intracluster"]
    foglio["A3"] = (
        f"Varianza intracluster W: da {_numero(w_prima)} a {_numero(voce['varianza_intracluster'])} "
        f"(riduzione {_numero(w_prima - voce['varianza_intracluster'])}); R² = {_numero(voce['r2'])}."
    )

    nomi = dati.nomi_per_etichetta
    alimenti = dict(zip(dati.etichette, dati.chiavi["numero_alimenti"]))

    # Elenco delle chiavi (colonne A-D), ordinato per cluster e nome.
    _intestazione(foglio, 5, 1, ["Cluster", "Id chiave", "Chiave", "Alimenti"])
    riga = 6
    for numero, cluster in enumerate(voce["composizione_cluster"], start=1):
        for etichetta in sorted(cluster, key=lambda e: nomi[e]):
            _cella_cluster(foglio.cell(riga, 1), numero)
            foglio.cell(riga, 2, int(etichetta))
            foglio.cell(riga, 3, nomi[etichetta])
            foglio.cell(riga, 4, int(alimenti[etichetta]))
            riga += 1

    # Riepilogo per cluster (colonne a destra dell'elenco).
    inizio = 6
    foglio.cell(4, inizio, NOTA_RIEPILOGO)
    _intestazione(foglio, 5, inizio, TITOLI_RIEPILOGO)
    composizione_precedente = [set(c) for c in precedente["composizione_cluster"]]
    indicatori = indicatori_partizione(voce["composizione_cluster"], dati)
    for numero, (cluster, valori) in enumerate(zip(voce["composizione_cluster"], indicatori), start=1):
        invariato = numero < k and set(cluster) == composizione_precedente[numero - 1]
        r = 5 + numero
        _cella_cluster(foglio.cell(r, inizio), numero)
        foglio.cell(r, inizio + 1, valori["numerosita"])
        foglio.cell(r, inizio + 2, valori["numero_alimenti"])
        foglio.cell(r, inizio + 3, valori["varianza_totale"]).number_format = "0.000"
        foglio.cell(r, inizio + 4, valori["deviazione_standard_totale"]).number_format = "0.000"
        media = valori["similarita_media"]
        foglio.cell(r, inizio + 5, media if media is not None else "—").number_format = "0.000"
        foglio.cell(r, inizio + 6, valori["rappresentante"])
        foglio.cell(r, inizio + 7, valori["similarita_rappresentante"]).number_format = "0.000"
        foglio.cell(r, inizio + 8, testo_origine(numero, k, voce["origine_cluster"][numero - 1], invariato))

    foglio.freeze_panes = "A6"
    larghezze = {"A": 9, "B": 10, "C": 30, "D": 10, "E": 3}
    larghezze.update({get_column_letter(inizio + j): w for j, w in enumerate([9, 9, 10, 16, 16, 14, 26, 18, 52])})
    _larghezze(foglio, larghezze)


def scrivi_excel(voci, dati: DatiEmbeddingChiavi, percorso, *, k_min=K_MIN_EXCEL) -> int:
    """Scrive il foglio Riepilogo e un foglio per ogni K >= k_min; restituisce il numero di fogli.

    ``voci`` deve partire da K = 1 (serve la partizione precedente a ogni K).
    """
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
    dati: DatiEmbeddingChiavi, cartella, *, k_min=K_MIN_EXCEL, k_max=K_MAX_EXCEL,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    voci = costruisci_partizioni(dati, k_max, n_init=n_init, random_state=random_state)
    verifica_partizioni(voci, dati.etichette)
    esito_csv = verifica_con_csv(voci, percorsi_output(cartella)["csv_partizioni"])
    percorso = percorso_excel(cartella, k_min, k_max)
    numero_fogli = scrivi_excel(voci, dati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_EXCEL)
    parser.add_argument("--k-max", type=int, default=K_MAX_EXCEL)
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO)
    parser.add_argument(
        "--cartella", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella dei risultati del k-means (default: data/analysis/semantica/clustering_kmeans)",
    )
    argomenti = parser.parse_args(argv)

    esito = genera_excel(
        carica_embedding_chiavi(modello=argomenti.modello), argomenti.cartella,
        k_min=argomenti.k_min, k_max=argomenti.k_max,
    )
    print(f"Excel generato: {esito.percorso} ({esito.numero_fogli} fogli).")
    if esito.verifica_csv == CSV_ASSENTE:
        print("ATTENZIONE: partizioni_kmeans.csv assente, confronto con il CSV non eseguito.")
    else:
        print("Composizioni verificate rispetto a partizioni_kmeans.csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
