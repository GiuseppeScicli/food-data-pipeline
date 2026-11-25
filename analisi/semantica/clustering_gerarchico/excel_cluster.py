"""Excel di sola visualizzazione delle partizioni delle chiavi da K = 2 a K = 65 e delle divisioni.

Il file è generato solo da questo modulo e sovrascritto a ogni esecuzione: non va
modificato a mano. Struttura, numerazione e colori sono quelli dell'Excel del
clustering gerarchico dei macronutrienti. Le 2560 dimensioni degli embedding non
hanno un significato proprio, quindi al posto di medie e varianze per variabile
il riepilogo di ogni cluster riporta numerosità, numero di alimenti, varianza e
deviazione standard intragruppo, similarità coseno media e chiave rappresentativa
(la più simile al centroide).

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.semantica.clustering_gerarchico.excel_cluster
    python -m analisi.semantica.clustering_gerarchico.excel_cluster --k-min 2 --k-max 30 --metodo complete

Prima di scrivere il file verifica che:
- a ogni K ogni chiave compaia in un solo cluster;
- tra K − 1 e K cambi un solo cluster, diviso nel cluster stesso e nel nuovo cluster K;
- le composizioni coincidano con ``fusioni_clustering.csv`` della stessa cartella,
  se esiste (altrimenti il file viene generato e la mancanza segnalata).

Il file è salvato in ``<cartella metodo>/fusioni_clustering/composizione_cluster_K{min}_K{max}_gerarchico.xlsx``.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.gerarchico.calcolo import storia_divisioni
from analisi.macro.clustering.gerarchico.excel_cluster import (
    CSV_ASSENTE,
    CSV_COINCIDE,
    SOTTOCARTELLA,
    StoriaNonCoerenteError,
    verifica_con_csv,
    verifica_storia,
)
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.semantica.clustering_gerarchico.calcolo import calcola_linkage_coseno, indicatori_cluster
from analisi.semantica.clustering_gerarchico.caricamento import (
    DatiEmbeddingChiavi,
    carica_embedding_chiavi,
)
from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT,
    METODO_PREDEFINITO,
    percorsi_output,
)
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO


K_MIN_PREDEFINITO = 2
K_MAX_PREDEFINITO = 65

FONT_TITOLO = Font(bold=True, size=14)
FONT_INTESTAZIONE = Font(bold=True)
RIEMPIMENTO_INTESTAZIONE = PatternFill("solid", fgColor="D9E2EC")

NOTA_RIEPILOGO = (
    "Varianza totale intragruppo: (1/n_k) · Σ ||x_i − c_k||² sui vettori a norma 1, con "
    "W = Σ (n_k / n) · varianza. Similarità media: media del coseno tra le coppie del cluster. "
    "Rappresentante: la chiave più simile al centroide."
)
TITOLI_RIEPILOGO = [
    "Cluster", "Chiavi", "Alimenti", "Varianza totale intragruppo",
    "Deviazione standard totale intragruppo", "Similarità coseno media",
    "Chiave rappresentativa", "Similarità del rappresentante al centroide", "Origine",
]

__all__ = [
    "CSV_ASSENTE",
    "CSV_COINCIDE",
    "EsitoExcel",
    "StoriaNonCoerenteError",
    "genera_excel",
    "percorso_excel",
]


@dataclass
class EsitoExcel:
    percorso: Path
    verifica_csv: str
    numero_fogli: int


def percorso_excel(cartella_metodo, k_min, k_max) -> Path:
    return Path(cartella_metodo) / SOTTOCARTELLA / f"composizione_cluster_K{k_min}_K{k_max}_gerarchico.xlsx"


def costruisci_storia(dati: DatiEmbeddingChiavi, k_max, *, metodo=METODO_PREDEFINITO) -> list[dict]:
    """Ricalcola il linkage coseno e restituisce la storia delle divisioni fino a k_max."""
    massimo = min(len(PALETTE), len(dati.etichette))
    if not 2 <= k_max <= massimo:
        raise ValueError(f"k_max deve essere tra 2 e {massimo} (numero di colori e di chiavi).")
    matrice = calcola_linkage_coseno(dati.vettori, metodo)
    return storia_divisioni(matrice, dati.etichette, dati.vettori, k_max)


def _numero(valore):
    return f"{valore:.3f}".replace(".", ",")


def frase_divisione(voce: dict) -> str:
    return (
        f"K = {voce['k']}: il cluster {voce['cluster_diviso']} "
        f"({voce['numerosita_cluster_diviso']} chiavi) si divide nel cluster "
        f"{voce['cluster_diviso']} ({voce['numerosita_figlio_conservato']}) e nel nuovo "
        f"cluster {voce['k']} ({voce['numerosita_nuovo_cluster']}) "
        f"alla distanza coseno {_numero(voce['distanza'])}."
    )


def _cella_cluster(cella, numero):
    cella.value = numero
    cella.fill = PatternFill("solid", fgColor=PALETTE[numero - 1].lstrip("#"))
    cella.font = Font(bold=True, color="FFFFFF")
    cella.alignment = Alignment(horizontal="center")


def _intestazione(foglio, riga, colonna, titoli):
    for i, titolo in enumerate(titoli):
        cella = foglio.cell(riga, colonna + i, titolo)
        cella.font = FONT_INTESTAZIONE
        cella.fill = RIEMPIMENTO_INTESTAZIONE
        cella.alignment = Alignment(wrap_text=True, vertical="top")


def _larghezze(foglio, larghezze):
    for colonna, larghezza in larghezze.items():
        foglio.column_dimensions[colonna].width = larghezza


def _foglio_storia(libro, storia):
    foglio = libro.active
    foglio.title = "Storia"
    foglio["A1"] = "Storia delle divisioni (lettura del dendrogramma dall'alto)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "A ogni K un solo cluster si divide: il figlio più numeroso conserva il numero, "
        "l'altro diventa il cluster K. Distanze coseno (1 − similarità). "
        "File generato dal codice: non modificare a mano."
    )
    titoli = [
        "K", "Cluster diviso", "Chiavi nel cluster diviso", "Resta nel cluster",
        "Chiavi che restano", "Nuovo cluster", "Chiavi nel nuovo cluster",
        "Distanza coseno", "W prima", "W dopo", "Riduzione di W", "R²",
    ]
    _intestazione(foglio, 4, 1, titoli)
    for riga, voce in enumerate(storia, start=5):
        foglio.cell(riga, 1, voce["k"])
        _cella_cluster(foglio.cell(riga, 2), voce["cluster_diviso"])
        foglio.cell(riga, 3, voce["numerosita_cluster_diviso"])
        _cella_cluster(foglio.cell(riga, 4), voce["cluster_diviso"])
        foglio.cell(riga, 5, voce["numerosita_figlio_conservato"])
        _cella_cluster(foglio.cell(riga, 6), voce["k"])
        foglio.cell(riga, 7, voce["numerosita_nuovo_cluster"])
        for colonna, chiave in [
            (8, "distanza"), (9, "varianza_intracluster_prima"), (10, "varianza_intracluster"),
            (11, "riduzione_varianza_intracluster"), (12, "r2"),
        ]:
            foglio.cell(riga, colonna, voce[chiave]).number_format = "0.000"
    foglio.freeze_panes = "A5"
    _larghezze(foglio, {get_column_letter(i): 14 for i in range(1, 13)})


def _foglio_k(libro, voce, dati: DatiEmbeddingChiavi):
    k = voce["k"]
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione delle chiavi in {k} cluster"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = frase_divisione(voce)
    foglio["A3"] = (
        f"Varianza intracluster W: da {_numero(voce['varianza_intracluster_prima'])} a "
        f"{_numero(voce['varianza_intracluster'])} (riduzione "
        f"{_numero(voce['riduzione_varianza_intracluster'])}); R² = {_numero(voce['r2'])}."
    )

    indice = {etichetta: i for i, etichetta in enumerate(dati.etichette)}
    nomi = dati.nomi_per_etichetta
    alimenti = dict(zip(dati.etichette, dati.chiavi["numero_alimenti"]))

    # Elenco delle chiavi (colonne A-D), ordinato per cluster e nome.
    _intestazione(foglio, 5, 1, ["Cluster", "Id chiave", "Chiave", "Alimenti"])
    riga = 6
    for numero, cluster in enumerate(voce["composizione"], start=1):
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
    for numero, cluster in enumerate(voce["composizione"], start=1):
        if numero == voce["cluster_diviso"]:
            origine = f"resta dopo la divisione del cluster {numero}"
        elif numero == k:
            origine = f"nuovo, dalla divisione del cluster {voce['cluster_diviso']}"
        else:
            origine = "invariato"
        indicatori = indicatori_cluster(
            dati.vettori[[indice[e] for e in cluster]], [nomi[e] for e in cluster]
        )
        r = 5 + numero
        _cella_cluster(foglio.cell(r, inizio), numero)
        foglio.cell(r, inizio + 1, indicatori["numerosita"])
        foglio.cell(r, inizio + 2, int(sum(alimenti[e] for e in cluster)))
        foglio.cell(r, inizio + 3, indicatori["varianza_totale"]).number_format = "0.000"
        foglio.cell(r, inizio + 4, indicatori["deviazione_standard_totale"]).number_format = "0.000"
        media = indicatori["similarita_media"]
        cella = foglio.cell(r, inizio + 5, media if media is not None else "—")
        cella.number_format = "0.000"
        foglio.cell(r, inizio + 6, indicatori["rappresentante"])
        foglio.cell(r, inizio + 7, indicatori["similarita_rappresentante"]).number_format = "0.000"
        foglio.cell(r, inizio + 8, origine)

    foglio.freeze_panes = "A6"
    larghezze = {"A": 9, "B": 10, "C": 30, "D": 10, "E": 3}
    larghezze.update({get_column_letter(inizio + j): w for j, w in enumerate([9, 9, 10, 16, 16, 14, 26, 18, 42])})
    _larghezze(foglio, larghezze)


def scrivi_excel(storia, dati: DatiEmbeddingChiavi, percorso, *, k_min=K_MIN_PREDEFINITO) -> int:
    """Scrive il foglio Storia e un foglio per ogni K >= k_min; restituisce il numero di fogli."""
    voci = [voce for voce in storia if voce["k"] >= k_min]
    if not voci:
        raise ValueError("Nessuna partizione da scrivere.")
    libro = Workbook()
    _foglio_storia(libro, voci)
    for voce in voci:
        _foglio_k(libro, voce, dati)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)


def genera_excel(
    dati: DatiEmbeddingChiavi, cartella_metodo, *, k_min=K_MIN_PREDEFINITO,
    k_max=K_MAX_PREDEFINITO, metodo=METODO_PREDEFINITO,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    storia = costruisci_storia(dati, k_max, metodo=metodo)
    verifica_storia(storia, dati.etichette)
    esito_csv = verifica_con_csv(storia, percorsi_output(cartella_metodo)["csv_fusioni"])
    percorso = percorso_excel(cartella_metodo, k_min, k_max)
    numero_fogli = scrivi_excel(storia, dati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument("--metodo", default=METODO_PREDEFINITO)
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO)
    parser.add_argument(
        "--cartella-metodo", type=Path, default=None,
        help="cartella dei risultati del metodo (default: data/analysis/semantica/clustering_gerarchico/<metodo>)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_metodo or CARTELLA_BASE_OUTPUT / argomenti.metodo

    esito = genera_excel(
        carica_embedding_chiavi(modello=argomenti.modello), cartella,
        k_min=argomenti.k_min, k_max=argomenti.k_max, metodo=argomenti.metodo,
    )
    print(f"Excel generato: {esito.percorso} ({esito.numero_fogli} fogli).")
    if esito.verifica_csv == CSV_ASSENTE:
        print("ATTENZIONE: fusioni_clustering.csv assente, confronto con il CSV non eseguito.")
    else:
        print("Composizioni verificate rispetto a fusioni_clustering.csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
