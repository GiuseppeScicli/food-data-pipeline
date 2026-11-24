"""Excel di sola visualizzazione delle partizioni da K = 2 a K = 65 e delle divisioni.

Il file è generato solo da questo modulo e sovrascritto a ogni esecuzione: non va
modificato a mano. Il dendrogramma è letto dall'alto (divisioni), con la stessa
numerazione e gli stessi colori dei dendrogrammi e del CSV delle fusioni. Nel
riepilogo per cluster di ogni foglio K ci sono numerosità, centroide (medie),
varianza di ogni nutriente, varianza totale intragruppo e deviazione standard
totale intragruppo (varianze di popolazione, divisore n_k).

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.clustering.gerarchico.excel_cluster
    python -m analisi.macro.clustering.gerarchico.excel_cluster --k-min 2 --k-max 65 --metodo complete

Prima di scrivere il file verifica che:
- a ogni K ogni alimento compaia in un solo cluster;
- tra K − 1 e K cambi un solo cluster, diviso nel cluster stesso e nel nuovo cluster K;
- le composizioni coincidano con ``fusioni_clustering.csv`` della stessa cartella,
  se esiste (altrimenti il file viene generato e la mancanza segnalata).

Il file è salvato in ``<cartella metodo>/fusioni_clustering/composizione_cluster_K{min}_K{max}_gerarchico.xlsx``.
"""

from __future__ import annotations

import argparse
import ast
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.gerarchico.calcolo import (
    calcola_dispersione_cluster,
    calcola_linkage,
    storia_divisioni,
)
from analisi.macro.clustering.gerarchico.caricamento import DatiMacronutrienti, carica_macronutrienti
from analisi.macro.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT,
    METODO_PREDEFINITO,
    percorsi_output,
)
from analisi.macro.clustering.gerarchico.palette import PALETTE


K_MIN_PREDEFINITO = 2
K_MAX_PREDEFINITO = 65
SOTTOCARTELLA = "fusioni_clustering"

CSV_COINCIDE = "coincide"
CSV_ASSENTE = "assente"

FONT_TITOLO = Font(bold=True, size=14)
FONT_INTESTAZIONE = Font(bold=True)
RIEMPIMENTO_INTESTAZIONE = PatternFill("solid", fgColor="D9E2EC")


class StoriaNonCoerenteError(RuntimeError):
    """La sequenza delle partizioni non rispetta le regole di divisione e numerazione."""


@dataclass
class EsitoExcel:
    percorso: Path
    verifica_csv: str
    numero_fogli: int


def percorso_excel(cartella_metodo, k_min, k_max) -> Path:
    return Path(cartella_metodo) / SOTTOCARTELLA / f"composizione_cluster_K{k_min}_K{k_max}_gerarchico.xlsx"


def costruisci_storia(dati: DatiMacronutrienti, k_max, *, metodo=METODO_PREDEFINITO) -> list[dict]:
    """Ricalcola il linkage dai dati e restituisce la storia delle divisioni fino a k_max."""
    nutrienti = _nutrienti(dati)
    if not 2 <= k_max <= min(len(PALETTE), len(dati.valori)):
        raise ValueError(
            f"k_max deve essere tra 2 e {min(len(PALETTE), len(dati.valori))} "
            "(numero di colori e di alimenti)."
        )
    valori = dati.valori[nutrienti].to_numpy(dtype=float)
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    return storia_divisioni(calcola_linkage(valori, metodo), codici, valori, k_max)


def verifica_storia(storia: list[dict], codici) -> None:
    """Controlla partizioni e divisioni; solleva StoriaNonCoerenteError al primo problema."""
    attesi = sorted(codici)
    precedente = [list(attesi)]
    for voce in storia:
        k, composizione = voce["k"], voce["composizione"]
        if len(composizione) != k or any(not cluster for cluster in composizione):
            raise StoriaNonCoerenteError(f"K = {k}: attesi {k} cluster non vuoti.")
        if sorted(c for cluster in composizione for c in cluster) != attesi:
            raise StoriaNonCoerenteError(f"K = {k}: ogni alimento deve stare in un solo cluster.")
        diviso = voce["cluster_diviso"]
        for numero in range(1, k):
            if numero != diviso and set(composizione[numero - 1]) != set(precedente[numero - 1]):
                raise StoriaNonCoerenteError(
                    f"K = {k}: il cluster {numero} cambia senza essere quello diviso."
                )
        unione = set(composizione[diviso - 1]) | set(composizione[k - 1])
        if unione != set(precedente[diviso - 1]):
            raise StoriaNonCoerenteError(
                f"K = {k}: i cluster {diviso} e {k} non ricompongono il cluster {diviso} di K = {k - 1}."
            )
        if len(composizione[diviso - 1]) < len(composizione[k - 1]):
            raise StoriaNonCoerenteError(
                f"K = {k}: il numero {diviso} deve restare al figlio più numeroso."
            )
        precedente = composizione


def verifica_con_csv(storia: list[dict], percorso_csv) -> str:
    """Confronta le composizioni con il CSV delle fusioni; CSV_ASSENTE se il file non c'è."""
    percorso_csv = Path(percorso_csv)
    if not percorso_csv.is_file():
        return CSV_ASSENTE
    fusioni = pd.read_csv(percorso_csv, usecols=["numero_cluster", "composizione_cluster"])
    per_k = dict(zip(fusioni["numero_cluster"], fusioni["composizione_cluster"]))
    for voce in storia:
        k = voce["k"]
        if k not in per_k:
            raise StoriaNonCoerenteError(f"Il CSV delle fusioni non contiene K = {k}.")
        dal_csv = [set(cluster) for cluster in ast.literal_eval(per_k[k])]
        if dal_csv != [set(cluster) for cluster in voce["composizione"]]:
            raise StoriaNonCoerenteError(
                f"K = {k}: composizioni diverse da {percorso_csv}. I dati sono cambiati "
                "dall'ultimo clustering: rieseguire clustering_gerarchico."
            )
    return CSV_COINCIDE


def _nutrienti(dati):
    return [c for c in dati.valori.columns if c not in ("codice_alimento", "nome_alimento")]


def _numero(valore):
    return f"{valore:.2f}".replace(".", ",")


def frase_divisione(voce: dict) -> str:
    return (
        f"K = {voce['k']}: il cluster {voce['cluster_diviso']} "
        f"({voce['numerosita_cluster_diviso']} alimenti) si divide nel cluster "
        f"{voce['cluster_diviso']} ({voce['numerosita_figlio_conservato']}) e nel nuovo "
        f"cluster {voce['k']} ({voce['numerosita_nuovo_cluster']}) "
        f"alla distanza {_numero(voce['distanza'])}."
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


def _larghezze(foglio, larghezze):
    for colonna, larghezza in larghezze.items():
        foglio.column_dimensions[colonna].width = larghezza


NOTA_DISPERSIONE = (
    "Varianze di popolazione (divisore n_k) intorno al centroide del cluster; la varianza "
    "totale intragruppo è la somma delle varianze dei nutrienti e W = Σ (n_k / n) · varianza totale."
)


def titoli_riepilogo_cluster(etichette_nutrienti) -> list[str]:
    """Intestazioni del riepilogo per cluster, condivise con l'Excel del k-means."""
    return [
        "Cluster", "Alimenti",
        *[f"Media {n}" for n in etichette_nutrienti],
        *[f"Varianza {n.replace('(g/100 g)', '((g/100 g)²)')}" for n in etichette_nutrienti],
        "Varianza totale intragruppo ((g/100 g)²)",
        "Deviazione standard totale intragruppo (g/100 g)",
        "Origine",
    ]


def scrivi_riga_riepilogo_cluster(foglio, riga, colonna, numero, valori_cluster, origine) -> None:
    """Scrive numero, numerosità, medie, varianze, varianza e deviazione standard totali, origine."""
    matrice = np.asarray(valori_cluster, dtype=float)
    dispersione = calcola_dispersione_cluster(matrice)
    _cella_cluster(foglio.cell(riga, colonna), numero)
    foglio.cell(riga, colonna + 1, len(matrice))
    numeri = [
        *[float(v) for v in matrice.mean(axis=0)],
        *dispersione["varianze"],
        dispersione["varianza_totale"],
        dispersione["deviazione_standard_totale"],
    ]
    for j, valore in enumerate(numeri):
        foglio.cell(riga, colonna + 2 + j, valore).number_format = "0.00"
    foglio.cell(riga, colonna + 2 + len(numeri), origine)


def larghezze_riepilogo_cluster(colonna, numero_nutrienti, larghezza_origine) -> dict:
    larghezze = {get_column_letter(colonna): 9, get_column_letter(colonna + 1): 9}
    numerici = 2 * numero_nutrienti + 2
    larghezze.update({get_column_letter(colonna + 2 + j): 22 for j in range(numerici)})
    larghezze[get_column_letter(colonna + 2 + numerici)] = larghezza_origine
    return larghezze


def _foglio_storia(libro, storia):
    foglio = libro.active
    foglio.title = "Storia"
    foglio["A1"] = "Storia delle divisioni (lettura del dendrogramma dall'alto)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "A ogni K un solo cluster si divide: il figlio più numeroso conserva il numero, "
        "l'altro diventa il cluster K. File generato dal codice: non modificare a mano."
    )
    titoli = [
        "K", "Cluster diviso", "Alimenti nel cluster diviso", "Resta nel cluster",
        "Alimenti che restano", "Nuovo cluster", "Alimenti nel nuovo cluster",
        "Distanza", "W prima", "W dopo", "Riduzione di W", "R²",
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
        for colonna, chiave, formato in [
            (8, "distanza", "0.00"),
            (9, "varianza_intracluster_prima", "0.00"),
            (10, "varianza_intracluster", "0.00"),
            (11, "riduzione_varianza_intracluster", "0.00"),
            (12, "r2", "0.000"),
        ]:
            cella = foglio.cell(riga, colonna, voce[chiave])
            cella.number_format = formato
    foglio.freeze_panes = "A5"
    _larghezze(foglio, {get_column_letter(i): 14 for i in range(1, 13)})


def _foglio_k(libro, voce, dati, nutrienti):
    k = voce["k"]
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione in {k} cluster"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = frase_divisione(voce)
    foglio["A3"] = (
        f"Varianza intracluster W: da {_numero(voce['varianza_intracluster_prima'])} a "
        f"{_numero(voce['varianza_intracluster'])} (riduzione "
        f"{_numero(voce['riduzione_varianza_intracluster'])}); "
        f"R² = {voce['r2']:.3f}".replace(".", ",") + "."
    )

    tabella = dati.valori.set_index("codice_alimento")
    etichette_nutrienti = [n.replace(" (g)", " (g/100 g)") for n in nutrienti]

    # Elenco degli alimenti (colonne A-F), ordinato per cluster.
    _intestazione(foglio, 5, 1, ["Cluster", "Codice", "Nome alimento", *etichette_nutrienti])
    riga = 6
    for numero, cluster in enumerate(voce["composizione"], start=1):
        for codice in sorted(cluster, key=lambda c: tabella.at[c, "nome_alimento"]):
            _cella_cluster(foglio.cell(riga, 1), numero)
            foglio.cell(riga, 2, codice)
            foglio.cell(riga, 3, tabella.at[codice, "nome_alimento"])
            for j, nutriente in enumerate(nutrienti):
                cella = foglio.cell(riga, 4 + j, float(tabella.at[codice, nutriente]))
                cella.number_format = "0.00"
            riga += 1

    # Riepilogo per cluster (colonne a destra dell'elenco).
    inizio = 4 + len(nutrienti) + 1
    foglio.cell(4, inizio, NOTA_DISPERSIONE)
    _intestazione(foglio, 5, inizio, titoli_riepilogo_cluster(etichette_nutrienti))
    for numero, cluster in enumerate(voce["composizione"], start=1):
        if numero == voce["cluster_diviso"]:
            origine = f"resta dopo la divisione del cluster {numero}"
        elif numero == k:
            origine = f"nuovo, dalla divisione del cluster {voce['cluster_diviso']}"
        else:
            origine = "invariato"
        scrivi_riga_riepilogo_cluster(
            foglio, 5 + numero, inizio, numero,
            tabella.loc[cluster, nutrienti].to_numpy(dtype=float), origine,
        )

    foglio.freeze_panes = "A6"
    larghezze = {"A": 9, "B": 9, "C": 48}
    larghezze.update({get_column_letter(4 + j): 16 for j in range(len(nutrienti))})
    larghezze.update(larghezze_riepilogo_cluster(inizio, len(nutrienti), 42))
    _larghezze(foglio, larghezze)


def scrivi_excel(storia, dati: DatiMacronutrienti, percorso, *, k_min=K_MIN_PREDEFINITO) -> int:
    """Scrive il foglio Storia e un foglio per ogni K >= k_min; restituisce il numero di fogli."""
    nutrienti = _nutrienti(dati)
    voci = [voce for voce in storia if voce["k"] >= k_min]
    if not voci:
        raise ValueError("Nessuna partizione da scrivere.")
    libro = Workbook()
    _foglio_storia(libro, voci)
    for voce in voci:
        _foglio_k(libro, voce, dati, nutrienti)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)


def genera_excel(
    dati: DatiMacronutrienti, cartella_metodo, *, k_min=K_MIN_PREDEFINITO,
    k_max=K_MAX_PREDEFINITO, metodo=METODO_PREDEFINITO,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    storia = costruisci_storia(dati, k_max, metodo=metodo)
    verifica_storia(storia, dati.valori["codice_alimento"].astype(str).tolist())
    esito_csv = verifica_con_csv(storia, percorsi_output(cartella_metodo)["csv_fusioni"])
    percorso = percorso_excel(cartella_metodo, k_min, k_max)
    numero_fogli = scrivi_excel(storia, dati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument("--metodo", default=METODO_PREDEFINITO)
    parser.add_argument(
        "--cartella-metodo", type=Path, default=None,
        help="cartella dei risultati del metodo (default: data/analysis/.../clustering_gerarchico/<metodo>)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_metodo or CARTELLA_BASE_OUTPUT / argomenti.metodo

    esito = genera_excel(
        carica_macronutrienti(), cartella,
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
