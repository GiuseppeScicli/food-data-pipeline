"""Excel di sola visualizzazione delle partizioni da K = 2 a K = 65 del clustering dei minerali.

Stessa struttura dell'Excel del clustering dei macronutrienti
(``analisi.macro.clustering.gerarchico.excel_cluster``), di cui riusa verifiche,
foglio "Storia" e stili, e dello stesso Excel degli aminoacidi. Il foglio di
ogni K tiene conto della standardizzazione:

- l'elenco degli alimenti riporta i valori standardizzati (z) usati nel
  clustering e, a destra, i valori originali in mg per 100 g;
- il riepilogo per cluster riporta numerosità, centroide e varianze sui valori
  standardizzati (varianze di popolazione, divisore n_k, coerenti con W), poi
  le medie dei valori originali in mg per leggere i cluster nelle unità del CREA.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.minerali.clustering.gerarchico.excel_cluster --metodo complete
    python -m analisi.minerali.clustering.gerarchico.excel_cluster --tutti

Prima di scrivere il file verifica che le partizioni siano coerenti e che
coincidano con ``fusioni_clustering.csv`` della stessa cartella, se esiste.
Il file è salvato in
``<cartella metodo>/fusioni_clustering/composizione_cluster_K{min}_K{max}_gerarchico.xlsx``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.gerarchico.calcolo import (
    calcola_dispersione_cluster,
    calcola_linkage,
    storia_divisioni,
)
from analisi.macro.clustering.gerarchico.excel_cluster import (
    CSV_ASSENTE,
    CSV_COINCIDE,
    FONT_TITOLO,
    EsitoExcel,
    StoriaNonCoerenteError,
    _cella_cluster,
    _foglio_storia,
    _intestazione,
    _larghezze,
    _numero,
    frase_divisione,
    percorso_excel,
    verifica_con_csv,
    verifica_storia,
)
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.minerali.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT,
    METODI,
    METODO_PREDEFINITO,
    percorsi_output,
    standardizza_minerali,
)
from analisi.minerali.pca.caricamento import DatiPCAMinerali, carica_dati_pca_minerali


K_MIN_PREDEFINITO = 2
K_MAX_PREDEFINITO = 65

NOTA_DISPERSIONE = (
    "Medie e varianze sui valori standardizzati (z) usati nel clustering; varianze di popolazione "
    "(divisore n_k) intorno al centroide; la varianza totale intragruppo è la somma delle varianze "
    "e W = Σ (n_k / n) · varianza totale. A destra le medie dei valori originali (mg/100 g)."
)

__all__ = [
    "CSV_ASSENTE",
    "CSV_COINCIDE",
    "EsitoExcel",
    "StoriaNonCoerenteError",
    "costruisci_storia",
    "genera_excel",
    "scrivi_excel",
]


def costruisci_storia(dati: DatiPCAMinerali, k_max, *, metodo=METODO_PREDEFINITO):
    """Standardizza, ricalcola il linkage e restituisce (storia fino a k_max, valori standardizzati)."""
    if not 2 <= k_max <= min(len(PALETTE), len(dati.valori)):
        raise ValueError(
            f"k_max deve essere tra 2 e {min(len(PALETTE), len(dati.valori))} "
            "(numero di colori e di alimenti)."
        )
    standardizzati, _, _ = standardizza_minerali(dati)
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    storia = storia_divisioni(calcola_linkage(standardizzati, metodo), codici, standardizzati, k_max)
    return storia, standardizzati


def _breve(minerale: str) -> str:
    """"Calcio (mg)" → "Calcio": l'unità è indicata nelle intestazioni."""
    return minerale.replace(" (mg)", "")


def titoli_riepilogo_cluster(minerali) -> list[str]:
    nomi = [_breve(m) for m in minerali]
    return [
        "Cluster", "Alimenti",
        *[f"Media z {m}" for m in nomi],
        *[f"Varianza z {m}" for m in nomi],
        "Varianza totale intragruppo (z)",
        "Deviazione standard totale intragruppo (z)",
        *[f"Media {m} (mg/100 g)" for m in nomi],
        "Origine",
    ]


def _scrivi_riga_riepilogo(foglio, riga, colonna, numero, z_cluster, originali_cluster, origine):
    dispersione = calcola_dispersione_cluster(z_cluster)
    _cella_cluster(foglio.cell(riga, colonna), numero)
    foglio.cell(riga, colonna + 1, len(z_cluster))
    numeri = [
        *[float(v) for v in np.mean(z_cluster, axis=0)],
        *dispersione["varianze"],
        dispersione["varianza_totale"],
        dispersione["deviazione_standard_totale"],
        *[float(v) for v in np.mean(originali_cluster, axis=0)],
    ]
    for j, valore in enumerate(numeri):
        foglio.cell(riga, colonna + 2 + j, valore).number_format = "0.00"
    foglio.cell(riga, colonna + 2 + len(numeri), origine)


def _foglio_k(libro, voce, dati: DatiPCAMinerali, standardizzati):
    k = voce["k"]
    minerali = dati.minerali
    numero_minerali = len(minerali)
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione in {k} cluster"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = frase_divisione(voce)
    foglio["A3"] = (
        f"Varianza intracluster W (valori standardizzati): da "
        f"{_numero(voce['varianza_intracluster_prima'])} a {_numero(voce['varianza_intracluster'])} "
        f"(riduzione {_numero(voce['riduzione_varianza_intracluster'])}); "
        f"R² = {voce['r2']:.3f}".replace(".", ",") + "."
    )

    codici = dati.valori["codice_alimento"].astype(str).tolist()
    posizione = {codice: i for i, codice in enumerate(codici)}
    nomi = dict(zip(codici, dati.valori["nome_alimento"]))
    categorie = dict(zip(codici, dati.valori["categoria"]))
    originali = dati.valori[minerali].to_numpy(dtype=float)

    titoli = [
        "Cluster", "Codice", "Nome alimento", "Categoria",
        *[f"z {_breve(m)}" for m in minerali],
        *[f"{_breve(m)} (mg/100 g)" for m in minerali],
    ]
    _intestazione(foglio, 5, 1, titoli)
    riga = 6
    for numero, cluster in enumerate(voce["composizione"], start=1):
        for codice in sorted(cluster, key=lambda c: nomi[c]):
            i = posizione[codice]
            _cella_cluster(foglio.cell(riga, 1), numero)
            foglio.cell(riga, 2, codice)
            foglio.cell(riga, 3, nomi[codice])
            foglio.cell(riga, 4, categorie[codice])
            for j, valore in enumerate([*standardizzati[i], *originali[i]]):
                foglio.cell(riga, 5 + j, float(valore)).number_format = "0.00"
            riga += 1

    inizio = 5 + 2 * numero_minerali + 1
    foglio.cell(4, inizio, NOTA_DISPERSIONE)
    _intestazione(foglio, 5, inizio, titoli_riepilogo_cluster(minerali))
    for numero, cluster in enumerate(voce["composizione"], start=1):
        if numero == voce["cluster_diviso"]:
            origine = f"resta dopo la divisione del cluster {numero}"
        elif numero == k:
            origine = f"nuovo, dalla divisione del cluster {voce['cluster_diviso']}"
        else:
            origine = "invariato"
        indici = [posizione[c] for c in cluster]
        _scrivi_riga_riepilogo(
            foglio, 5 + numero, inizio, numero, standardizzati[indici], originali[indici], origine,
        )

    foglio.freeze_panes = "A6"
    larghezze = {"A": 9, "B": 9, "C": 48, "D": 28}
    larghezze.update({get_column_letter(5 + j): 14 for j in range(2 * numero_minerali)})
    numerici = 3 * numero_minerali + 2
    larghezze.update({get_column_letter(inizio): 9, get_column_letter(inizio + 1): 9})
    larghezze.update({get_column_letter(inizio + 2 + j): 18 for j in range(numerici)})
    larghezze[get_column_letter(inizio + 2 + numerici)] = 42
    _larghezze(foglio, larghezze)


def scrivi_excel(storia, dati: DatiPCAMinerali, standardizzati, percorso, *, k_min=K_MIN_PREDEFINITO) -> int:
    """Scrive il foglio Storia e un foglio per ogni K >= k_min; restituisce il numero di fogli."""
    voci = [voce for voce in storia if voce["k"] >= k_min]
    if not voci:
        raise ValueError("Nessuna partizione da scrivere.")
    libro = Workbook()
    _foglio_storia(libro, voci)
    for voce in voci:
        _foglio_k(libro, voce, dati, standardizzati)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)


def genera_excel(
    dati: DatiPCAMinerali, cartella_metodo, *, k_min=K_MIN_PREDEFINITO,
    k_max=K_MAX_PREDEFINITO, metodo=METODO_PREDEFINITO,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    storia, standardizzati = costruisci_storia(dati, k_max, metodo=metodo)
    verifica_storia(storia, dati.valori["codice_alimento"].astype(str).tolist())
    esito_csv = verifica_con_csv(storia, percorsi_output(cartella_metodo)["csv_fusioni"])
    percorso = percorso_excel(cartella_metodo, k_min, k_max)
    numero_fogli = scrivi_excel(storia, dati, standardizzati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    gruppo = parser.add_mutually_exclusive_group()
    gruppo.add_argument("--metodo", choices=METODI, default=METODO_PREDEFINITO)
    gruppo.add_argument("--tutti", action="store_true", help="genera l'Excel sia per complete sia per ward")
    parser.add_argument(
        "--cartella-base", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella con una sottocartella per metodo (default: data/analysis/minerali/clustering_gerarchico)",
    )
    argomenti = parser.parse_args(argv)
    metodi = METODI if argomenti.tutti else (argomenti.metodo,)

    dati = carica_dati_pca_minerali()
    for metodo in metodi:
        esito = genera_excel(
            dati, argomenti.cartella_base / metodo,
            k_min=argomenti.k_min, k_max=argomenti.k_max, metodo=metodo,
        )
        print(f"Excel {metodo} generato: {esito.percorso} ({esito.numero_fogli} fogli).")
        if esito.verifica_csv == CSV_ASSENTE:
            print("ATTENZIONE: fusioni_clustering.csv assente, confronto con il CSV non eseguito.")
        else:
            print("Composizioni verificate rispetto a fusioni_clustering.csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
