"""Excel di sola visualizzazione delle partizioni gerarchiche standardizzate da K = 2 a K = 65.

Stessa struttura dell'Excel del gerarchico in grammi (foglio "Storia" e un
foglio per K, stessi colori e numerazione), con i valori standardizzati usati
nel clustering e le medie in grammi (vedi ``analisi.macro.standardizzato.excel``).

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.excel_gerarchico
    python -m analisi.macro.standardizzato.excel_gerarchico --metodo ward

Prima di scrivere il file verifica che le partizioni siano coerenti e che
coincidano con ``fusioni_clustering.csv`` della stessa cartella, se esiste.
Il file è salvato in
``<cartella metodo>/fusioni_clustering/composizione_cluster_K{min}_K{max}_gerarchico.xlsx``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import Workbook

from analisi.macro.clustering.gerarchico import excel_cluster as excel_grammi
from analisi.macro.clustering.gerarchico.excel_cluster import (
    CSV_ASSENTE,
    FONT_TITOLO,
    EsitoExcel,
    _foglio_storia,
    _numero,
    frase_divisione,
    percorso_excel,
    verifica_con_csv,
    verifica_storia,
)
from analisi.macro.standardizzato.caricamento import DatiMacroStandardizzati, carica_macro_standardizzati
from analisi.macro.standardizzato.clustering_gerarchico import (
    CARTELLA_BASE_GERARCHICO,
    METODI,
    METODO_PREDEFINITO,
    percorsi_output,
)
from analisi.macro.standardizzato.excel import scrivi_partizione


K_MIN_PREDEFINITO = 2
K_MAX_PREDEFINITO = 65


def costruisci_storia(dati: DatiMacroStandardizzati, k_max, *, metodo=METODO_PREDEFINITO) -> list[dict]:
    """Storia delle divisioni fino a ``k_max`` sui valori standardizzati."""
    return excel_grammi.costruisci_storia(dati.come_dati_z(), k_max, metodo=metodo)


def _origine(voce, numero) -> str:
    if numero == voce["cluster_diviso"]:
        return f"resta dopo la divisione del cluster {numero}"
    if numero == voce["k"]:
        return f"nuovo, dalla divisione del cluster {voce['cluster_diviso']}"
    return "invariato"


def _foglio_k(libro, voce, dati: DatiMacroStandardizzati):
    k = voce["k"]
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Partizione in {k} cluster (valori standardizzati)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = frase_divisione(voce)
    foglio["A3"] = (
        f"Varianza intracluster W (valori standardizzati): da "
        f"{_numero(voce['varianza_intracluster_prima'])} a {_numero(voce['varianza_intracluster'])} "
        f"(riduzione {_numero(voce['riduzione_varianza_intracluster'])}); "
        f"R² = {voce['r2']:.3f}".replace(".", ",") + "."
    )
    origini = [_origine(voce, numero) for numero in range(1, k + 1)]
    scrivi_partizione(foglio, voce["composizione"], origini, dati)


def scrivi_excel(storia, dati: DatiMacroStandardizzati, percorso, *, k_min=K_MIN_PREDEFINITO) -> int:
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
    dati: DatiMacroStandardizzati, cartella_metodo, *, k_min=K_MIN_PREDEFINITO,
    k_max=K_MAX_PREDEFINITO, metodo=METODO_PREDEFINITO,
) -> EsitoExcel:
    """Ricalcola, verifica e scrive l'Excel. Non scrive nulla se una verifica fallisce."""
    if not 2 <= k_min <= k_max:
        raise ValueError("Serve 2 <= k_min <= k_max.")
    storia = costruisci_storia(dati, k_max, metodo=metodo)
    verifica_storia(storia, dati.codici)
    esito_csv = verifica_con_csv(storia, percorsi_output(cartella_metodo)["csv_fusioni"])
    percorso = percorso_excel(cartella_metodo, k_min, k_max)
    numero_fogli = scrivi_excel(storia, dati, percorso, k_min=k_min)
    return EsitoExcel(percorso=percorso, verifica_csv=esito_csv, numero_fogli=numero_fogli)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument("--metodo", choices=METODI, default=METODO_PREDEFINITO)
    parser.add_argument(
        "--cartella-base", type=Path, default=CARTELLA_BASE_GERARCHICO,
        help="cartella con una sottocartella per metodo "
             "(default: data/analysis/macronutrienti/standardizzato/clustering_gerarchico)",
    )
    argomenti = parser.parse_args(argv)

    esito = genera_excel(
        carica_macro_standardizzati(), argomenti.cartella_base / argomenti.metodo,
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
