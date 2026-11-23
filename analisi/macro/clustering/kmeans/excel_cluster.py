"""Excel di sola visualizzazione delle partizioni k-means da K = 2 a K = 16.

Il file è generato solo da questo modulo e sovrascritto a ogni esecuzione: non va
modificato a mano. Ha la stessa struttura dell'Excel del clustering gerarchico
(``composizione_cluster_K2_K16_gerarchico.xlsx``) per il confronto diretto: un foglio
"Riepilogo" e un foglio per K, con gli stessi colori e la stessa numerazione del
grafico 3D e del CSV delle partizioni.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.clustering.kmeans.excel_cluster
    python -m analisi.macro.clustering.kmeans.excel_cluster --k-min 2 --k-max 16

Prima di scrivere il file verifica che:
- a ogni K ci siano K cluster non vuoti e ogni alimento compaia in un solo cluster;
- la numerazione rispetti la regola (abbinamento ai cluster di K − 1 per massima
  sovrapposizione, cluster nuovo con il numero K);
- le composizioni coincidano con le righe K = 1..K max di ``partizioni_kmeans.csv``
  (calcolato fino a K = 65) della stessa cartella,
  se esiste (altrimenti il file viene generato e la mancanza segnalata).

Il file è salvato in ``<cartella>/partizioni/composizione_cluster_K{min}_K{max}_kmeans.xlsx``.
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
from openpyxl.utils import get_column_letter
from scipy.optimize import linear_sum_assignment

from analisi.macro.clustering.gerarchico.caricamento import DatiMacronutrienti, carica_macronutrienti
from analisi.macro.clustering.gerarchico.excel_cluster import (
    FONT_TITOLO,
    _cella_cluster,
    _intestazione,
    _larghezze,
    _numero,
    _nutrienti,
)
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.macro.clustering.kmeans.calcolo import (
    K_MAX_EXCEL,
    K_MIN_EXCEL,
    N_INIT,
    RANDOM_STATE,
    partizioni_kmeans,
    tabella_sovrapposizione,
)
from analisi.macro.clustering.kmeans.clustering_kmeans import CARTELLA_BASE_OUTPUT, percorsi_output


SOTTOCARTELLA = "partizioni"

CSV_COINCIDE = "coincide"
CSV_ASSENTE = "assente"


class PartizioniNonCoerentiError(RuntimeError):
    """Le partizioni non rispettano le regole di composizione e numerazione."""


@dataclass
class EsitoExcel:
    percorso: Path
    verifica_csv: str
    numero_fogli: int


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / SOTTOCARTELLA / f"composizione_cluster_K{k_min}_K{k_max}_kmeans.xlsx"


def costruisci_partizioni(
    dati: DatiMacronutrienti, k_max, *, n_init=N_INIT, random_state=RANDOM_STATE,
) -> list[dict]:
    """Ricalcola il k-means fino a ``k_max`` (di default con i parametri dello script principale).

    Basta calcolare fino a ``k_max``: la numerazione di ogni K dipende solo dai K
    precedenti, quindi coincide con quella del CSV calcolato fino a 65.
    """
    if not 2 <= k_max <= len(PALETTE):
        raise ValueError(f"k_max deve essere tra 2 e {len(PALETTE)} (numero di colori).")
    nutrienti = _nutrienti(dati)
    valori = dati.valori[nutrienti].to_numpy(dtype=float)
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    voci, _ = partizioni_kmeans(valori, codici, k_max, n_init=n_init, random_state=random_state)
    return voci


def verifica_partizioni(voci: list[dict], codici) -> None:
    """Controlla composizioni e numerazione; solleva PartizioniNonCoerentiError al primo problema."""
    attesi = sorted(str(c) for c in codici)
    posizione = {c: i for i, c in enumerate(attesi)}
    precedenti = None
    for voce in voci:
        k, composizione = voce["numero_cluster"], voce["composizione_cluster"]
        if len(composizione) != k or any(not cluster for cluster in composizione):
            raise PartizioniNonCoerentiError(f"K = {k}: attesi {k} cluster non vuoti.")
        if sorted(c for cluster in composizione for c in cluster) != attesi:
            raise PartizioniNonCoerentiError(f"K = {k}: ogni alimento deve stare in un solo cluster.")
        etichette = np.empty(len(attesi), dtype=int)
        for numero, cluster in enumerate(composizione):
            etichette[[posizione[c] for c in cluster]] = numero
        if precedenti is not None and precedenti.max() + 2 == k:
            # La numerazione è corretta se l'abbinamento "cluster j ↔ cluster j di K − 1"
            # ha la massima sovrapposizione possibile (a parità, più abbinamenti sono validi).
            tabella = tabella_sovrapposizione(precedenti, etichette, k - 1, k)
            righe, colonne = linear_sum_assignment(tabella, maximize=True)
            if np.trace(tabella[: k - 1]) != tabella[righe, colonne].sum():
                raise PartizioniNonCoerentiError(
                    f"K = {k}: la numerazione non segue l'abbinamento con K = {k - 1}."
                )
        precedenti = etichette


def verifica_con_csv(voci: list[dict], percorso_csv) -> str:
    """Confronta le composizioni con il CSV delle partizioni; CSV_ASSENTE se il file non c'è."""
    percorso_csv = Path(percorso_csv)
    if not percorso_csv.is_file():
        return CSV_ASSENTE
    tabella = pd.read_csv(percorso_csv, usecols=["numero_cluster", "composizione_cluster"])
    per_k = dict(zip(tabella["numero_cluster"], tabella["composizione_cluster"]))
    for voce in voci:
        k = voce["numero_cluster"]
        if k not in per_k:
            raise PartizioniNonCoerentiError(f"Il CSV delle partizioni non contiene K = {k}.")
        dal_csv = [set(cluster) for cluster in ast.literal_eval(per_k[k])]
        if dal_csv != [set(cluster) for cluster in voce["composizione_cluster"]]:
            raise PartizioniNonCoerentiError(
                f"K = {k}: composizioni diverse da {percorso_csv}. I dati sono cambiati "
                "dall'ultima esecuzione: rieseguire clustering_kmeans."
            )
    return CSV_COINCIDE


def _foglio_riepilogo(libro, voci_con_precedente):
    foglio = libro.active
    foglio.title = "Riepilogo"
    foglio["A1"] = "Riepilogo delle partizioni k-means"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "W prima: varianza intracluster con K − 1 cluster; W dopo: con K cluster. "
        "File generato dal codice: non modificare a mano."
    )
    _intestazione(foglio, 4, 1, ["K", "W prima", "W dopo", "Riduzione di W", "R²"])
    for riga, (voce, precedente) in enumerate(voci_con_precedente, start=5):
        foglio.cell(riga, 1, voce["numero_cluster"])
        w_prima = precedente["varianza_intracluster"]
        for colonna, valore, formato in [
            (2, w_prima, "0.00"),
            (3, voce["varianza_intracluster"], "0.00"),
            (4, w_prima - voce["varianza_intracluster"], "0.00"),
            (5, voce["r2"], "0.000"),
        ]:
            foglio.cell(riga, colonna, valore).number_format = formato
    foglio.freeze_panes = "A5"
    _larghezze(foglio, {get_column_letter(i): 14 for i in range(1, 6)})


def _testo_origine(numero, k, origine, invariato):
    precedente, comuni, numerosita = origine
    if invariato:
        return f"invariato (cluster {precedente} di K = {k - 1})"
    testo = f"in prevalenza dal cluster {precedente} di K = {k - 1} ({comuni} su {numerosita} alimenti)"
    return f"nuovo, {testo}" if numero == k else testo


def _foglio_k(libro, voce, precedente, dati, nutrienti):
    k = voce["numero_cluster"]
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione k-means in {k} cluster"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        f"Rispetto a K = {k - 1}: {voce['alimenti_che_cambiano_cluster']} alimenti cambiano "
        f"numero di cluster; il cluster {k} è il nuovo."
    )
    w_prima = precedente["varianza_intracluster"]
    foglio["A3"] = (
        f"Varianza intracluster W: da {_numero(w_prima)} a "
        f"{_numero(voce['varianza_intracluster'])} (riduzione "
        f"{_numero(w_prima - voce['varianza_intracluster'])}); "
        f"R² = {voce['r2']:.3f}".replace(".", ",") + "."
    )

    tabella = dati.valori.set_index("codice_alimento")
    etichette_nutrienti = [n.replace(" (g)", " (g/100 g)") for n in nutrienti]

    _intestazione(foglio, 5, 1, ["Cluster", "Codice", "Nome alimento", *etichette_nutrienti])
    riga = 6
    for numero, cluster in enumerate(voce["composizione_cluster"], start=1):
        for codice in sorted(cluster, key=lambda c: tabella.at[c, "nome_alimento"]):
            _cella_cluster(foglio.cell(riga, 1), numero)
            foglio.cell(riga, 2, codice)
            foglio.cell(riga, 3, tabella.at[codice, "nome_alimento"])
            for j, nutriente in enumerate(nutrienti):
                foglio.cell(riga, 4 + j, float(tabella.at[codice, nutriente])).number_format = "0.00"
            riga += 1

    inizio = 4 + len(nutrienti) + 1
    _intestazione(
        foglio, 5, inizio,
        ["Cluster", "Alimenti", *[f"Media {n}" for n in etichette_nutrienti], "Origine"],
    )
    composizione_precedente = [set(c) for c in precedente["composizione_cluster"]]
    for numero, cluster in enumerate(voce["composizione_cluster"], start=1):
        r = 5 + numero
        _cella_cluster(foglio.cell(r, inizio), numero)
        foglio.cell(r, inizio + 1, len(cluster))
        medie = tabella.loc[cluster, nutrienti].mean()
        for j, nutriente in enumerate(nutrienti):
            foglio.cell(r, inizio + 2 + j, float(medie[nutriente])).number_format = "0.00"
        origine = voce["origine_cluster"][numero - 1]
        invariato = numero < k and set(cluster) == composizione_precedente[numero - 1]
        foglio.cell(r, inizio + 2 + len(nutrienti), _testo_origine(numero, k, origine, invariato))

    foglio.freeze_panes = "A6"
    larghezze = {"A": 9, "B": 9, "C": 48}
    larghezze.update({get_column_letter(4 + j): 16 for j in range(len(nutrienti))})
    larghezze[get_column_letter(inizio)] = 9
    larghezze[get_column_letter(inizio + 1)] = 9
    larghezze.update({get_column_letter(inizio + 2 + j): 22 for j in range(len(nutrienti))})
    larghezze[get_column_letter(inizio + 2 + len(nutrienti))] = 60
    _larghezze(foglio, larghezze)


def scrivi_excel(voci, dati: DatiMacronutrienti, percorso, *, k_min=K_MIN_EXCEL) -> int:
    """Scrive il foglio Riepilogo e un foglio per ogni K >= k_min; restituisce il numero di fogli.

    ``voci`` deve partire da K = 1 (serve la partizione precedente a ogni K).
    """
    nutrienti = _nutrienti(dati)
    per_k = {voce["numero_cluster"]: voce for voce in voci}
    coppie = [(voce, per_k[voce["numero_cluster"] - 1]) for voce in voci
              if voce["numero_cluster"] >= max(k_min, 2)]
    if not coppie:
        raise ValueError("Nessuna partizione da scrivere.")
    libro = Workbook()
    _foglio_riepilogo(libro, coppie)
    for voce, precedente in coppie:
        _foglio_k(libro, voce, precedente, dati, nutrienti)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)


def genera_excel(
    dati: DatiMacronutrienti, cartella, *, k_min=K_MIN_EXCEL, k_max=K_MAX_EXCEL,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    voci = costruisci_partizioni(dati, k_max, n_init=n_init, random_state=random_state)
    verifica_partizioni(voci, dati.valori["codice_alimento"].astype(str).tolist())
    esito_csv = verifica_con_csv(voci, percorsi_output(cartella)["csv_partizioni"])
    percorso = percorso_excel(cartella, k_min, k_max)
    numero_fogli = scrivi_excel(voci, dati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_EXCEL)
    parser.add_argument("--k-max", type=int, default=K_MAX_EXCEL)
    parser.add_argument(
        "--cartella", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella dei risultati del k-means (default: data/analysis/macronutrienti/clustering_kmeans)",
    )
    argomenti = parser.parse_args(argv)

    esito = genera_excel(carica_macronutrienti(), argomenti.cartella, k_min=argomenti.k_min, k_max=argomenti.k_max)
    print(f"Excel generato: {esito.percorso} ({esito.numero_fogli} fogli).")
    if esito.verifica_csv == CSV_ASSENTE:
        print("ATTENZIONE: partizioni_kmeans.csv assente, confronto con il CSV non eseguito.")
    else:
        print("Composizioni verificate rispetto a partizioni_kmeans.csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
