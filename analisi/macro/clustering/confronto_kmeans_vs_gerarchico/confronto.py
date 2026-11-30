"""Confronto tra le partizioni k-means e gerarchiche (complete) con ARI e AMI per K = 2..65.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto
    python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto --k-min 2 --k-max 65 --cartella-output <dir>

Le partizioni dei due metodi sono ricalcolate dai dati con le funzioni e i
parametri degli Excel già esistenti (stessa numerazione e stessi colori):
``costruisci_partizioni`` del k-means e ``costruisci_storia`` del gerarchico.
Prima di confrontarle si verifica che:

- a ogni K ogni metodo abbia K cluster non vuoti sugli stessi alimenti;
- le composizioni coincidano con ``partizioni_kmeans.csv`` e con
  ``fusioni_clustering.csv`` del gerarchico, se esistono (altrimenti il confronto
  viene eseguito e la mancanza segnalata; se differiscono l'esecuzione si blocca).

Produce nella cartella di output (default
``data/analysis/macronutrienti/clustering_confronto``):

- ``confronto_kmeans_gerarchico_K{min}_K{max}.xlsx``: ARI e AMI per K, matrici ARI
  e AMI, tabelle di contingenza, metadati;
- ``grafici/ari_ami_per_k.png``: ARI e AMI al variare di K;
- ``abbinamenti_cluster_K{min}_K{max}.xlsx``: cluster abbinati dall'assegnazione
  ungherese messi uno accanto all'altro, con riepilogo delle coppie;
- ``grafici/confronto_3d_K{min}_K{max3d}.html``: pagina 3D con barra laterale per
  scegliere K e una coppia abbinata alla volta, solo fino a K = 16 (``K_MAX_3D``),
  cioè max3d = min(K max, 16); non viene scritta se K min supera 16;
- ``riepilogo.json``: parametri, verifiche, indici per K, stato finale.

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/confronto_kmeans_gerarchico/.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import sklearn

from analisi.comune.output import percorsi_relativi
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import (
    METODO_AMI,
    SOGLIA_JACCARD_DEBOLE,
    abbinamenti_per_k,
    ami,
    ari,
    confronta_per_k,
    etichette_da_composizione,
    matrice_indice,
)
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_confronto import (
    percorso_excel,
    scrivi_excel,
    testo_soglie,
)
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_abbinamenti import (
    percorso_excel as percorso_excel_abbinamenti,
    scrivi_excel_abbinamenti,
)
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.grafici import grafico_ari_ami
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.grafici_interattivi import pagina_confronto_3d
from analisi.macro.clustering.gerarchico.excel_cluster import _nutrienti
from analisi.macro.clustering.gerarchico import excel_cluster as excel_gerarchico
from analisi.macro.clustering.gerarchico.caricamento import DatiMacronutrienti, carica_macronutrienti
from analisi.macro.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    METODO_PREDEFINITO as METODO_GERARCHICO,
)
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.macro.clustering.kmeans import excel_cluster as excel_kmeans
from analisi.macro.clustering.kmeans.calcolo import (
    INIT,
    K_MAX_3D,
    K_MAX_EXCEL,
    K_MIN_EXCEL,
    MAX_ITER,
    N_INIT,
    RANDOM_STATE,
)
from analisi.macro.clustering.kmeans.clustering_kmeans import CARTELLA_BASE_OUTPUT as CARTELLA_KMEANS
from analisi.macro.clustering.kmeans.grafici_interattivi import NOTA_VALORI_3D


RADICE_PROGETTO = Path(__file__).resolve().parents[4]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "macronutrienti" / "clustering_confronto"
CSV_KMEANS_PREDEFINITO = CARTELLA_KMEANS / "partizioni_kmeans.csv"
CSV_GERARCHICO_PREDEFINITO = CARTELLA_GERARCHICO / METODO_GERARCHICO / "fusioni_clustering.csv"

K_MIN_PREDEFINITO = K_MIN_EXCEL
K_MAX_PREDEFINITO = K_MAX_EXCEL

CSV_COINCIDE = "coincide"
CSV_ASSENTE = "assente"
CONTROLLO_NON_RICHIESTO = "non_richiesto"
DESCRIZIONE_VALORI_PREDEFINITA = "valori non standardizzati"


def k_max_3d(k_max) -> int:
    """K massimo della pagina 3D: il grafico 3D resta limitato a K_MAX_3D."""
    return min(k_max, K_MAX_3D)


def percorsi_output(cartella, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "excel": percorso_excel(cartella, k_min, k_max),
        "grafico": cartella / "grafici" / "ari_ami_per_k.png",
        "excel_abbinamenti": percorso_excel_abbinamenti(cartella, k_min, k_max),
        "html_3d": cartella / "grafici" / f"confronto_3d_K{k_min}_K{k_max_3d(k_max)}.html",
        "json_riepilogo": cartella / "riepilogo.json",
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def commit_git() -> str | None:
    """Commit corrente del repository, con ``-dirty`` se ci sono modifiche; None se non disponibile."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=RADICE_PROGETTO,
            capture_output=True, text=True, check=True, timeout=10,
        ).stdout.strip()
        modifiche = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"], cwd=RADICE_PROGETTO,
            capture_output=True, text=True, check=True, timeout=10,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return f"{commit}-dirty" if modifiche else commit


def _verifica_csv(funzione, voci, percorso_csv) -> str:
    """Esito del confronto con un CSV salvato; gli errori di incoerenza si propagano.

    ``funzione`` è ``verifica_con_csv`` del k-means o del gerarchico: entrambe
    restituiscono "coincide" o "assente" (CSV_COINCIDE, CSV_ASSENTE).
    """
    if percorso_csv is None:
        return CONTROLLO_NON_RICHIESTO
    return funzione(voci, percorso_csv)


def partizioni_per_k(
    dati: DatiMacronutrienti, k_min, k_max, *, n_init=N_INIT, random_state=RANDOM_STATE,
    csv_kmeans=None, csv_gerarchico=None,
):
    """Ricalcola, verifica e converte in etichette le partizioni dei due metodi per K = k_min..k_max.

    Restituisce (etichette k-means per K, etichette gerarchico per K, esiti delle verifiche sui CSV).
    """
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    voci_kmeans = excel_kmeans.costruisci_partizioni(dati, k_max, n_init=n_init, random_state=random_state)
    excel_kmeans.verifica_partizioni(voci_kmeans, codici)
    storia = excel_gerarchico.costruisci_storia(dati, k_max, metodo=METODO_GERARCHICO)
    excel_gerarchico.verifica_storia(storia, codici)
    verifiche = {
        "csv_kmeans": _verifica_csv(excel_kmeans.verifica_con_csv, voci_kmeans, csv_kmeans),
        "csv_gerarchico": _verifica_csv(excel_gerarchico.verifica_con_csv, storia, csv_gerarchico),
    }
    kmeans = {
        voce["numero_cluster"]: etichette_da_composizione(voce["composizione_cluster"], codici)
        for voce in voci_kmeans if k_min <= voce["numero_cluster"] <= k_max
    }
    gerarchico = {
        voce["k"]: etichette_da_composizione(voce["composizione"], codici)
        for voce in storia if k_min <= voce["k"] <= k_max
    }
    return kmeans, gerarchico, verifiche


def esegui_confronto(
    dati: DatiMacronutrienti, cartella_output, *, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO,
    csv_kmeans=None, csv_gerarchico=None, n_init=N_INIT, random_state=RANDOM_STATE,
    descrizione_valori=DESCRIZIONE_VALORI_PREDEFINITA, nota_3d=NOTA_VALORI_3D,
    riepilogo_aggiuntivo=None,
) -> dict:
    """Esegue il confronto e salva i due Excel, i due grafici e il riepilogo.

    I due metodi lavorano sulle colonne dei nutrienti di ``dati.valori`` così come
    sono: per il confronto standardizzato si passano i valori già standardizzati,
    con ``descrizione_valori`` (metadati dell'Excel), ``nota_3d`` (pagina 3D) e
    ``riepilogo_aggiuntivo`` (chiavi in più nel riepilogo) che lo dichiarano.

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``. Excel e grafici sono
    scritti solo se tutte le verifiche sono superate.
    """
    percorsi = percorsi_output(cartella_output, k_min, k_max)
    riepilogo = {
        "tipo_analisi": "confronto k-means vs gerarchico",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit_git": commit_git(),
        "k_minimo": k_min,
        "k_massimo": k_max,
        "metodo_gerarchico": METODO_GERARCHICO,
        "parametri_kmeans": {
            "init": INIT, "n_init": n_init, "max_iter": MAX_ITER, "random_state": random_state,
        },
        "indici": {
            "ari": "sklearn.metrics.adjusted_rand_score",
            "ami": f"sklearn.metrics.adjusted_mutual_info_score (average_method='{METODO_AMI}')",
            "quota_concordante": "abbinamento uno a uno dei cluster con assegnazione ungherese",
        },
        "lettura_convenzionale": testo_soglie(),
        "soglia_jaccard_abbinamento_debole": SOGLIA_JACCARD_DEBOLE,
        "versione_scikit_learn": sklearn.__version__,
        "numero_alimenti_utilizzati": len(dati.valori),
        "csv_kmeans": None if csv_kmeans is None else str(csv_kmeans),
        "csv_gerarchico": None if csv_gerarchico is None else str(csv_gerarchico),
        "percorsi": {nome: str(p) for nome, p in percorsi.items()},
        **(riepilogo_aggiuntivo or {}),
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    for nome, valore in (("k_min", k_min), ("k_max", k_max)):
        if isinstance(valore, bool) or not isinstance(valore, int):
            motivo = f"{nome} deve essere un intero."
            chiudi("non_eseguito", motivo)
            raise ValueError(motivo)
    limite = min(len(PALETTE), len(dati.valori) - 1)
    if not 2 <= k_min <= k_max <= limite:
        motivo = f"Serve 2 <= k_min <= k_max <= {limite} (colori disponibili e alimenti − 1)."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        kmeans, gerarchico, verifiche = partizioni_per_k(
            dati, k_min, k_max, n_init=n_init, random_state=random_state,
            csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico,
        )
        riepilogo["verifiche"] = verifiche
        voci = confronta_per_k(kmeans, gerarchico)
        matrice_ari = matrice_indice(kmeans, gerarchico, ari)
        matrice_ami = matrice_indice(kmeans, gerarchico, ami)
        riepilogo["indici_per_k"] = [
            {
                "k": voce["k"],
                "ari": voce["ari"],
                "ami": voce["ami"],
                "interpretazione_ari": voce["interpretazione_ari"],
                "interpretazione_ami": voce["interpretazione_ami"],
                "quota_concordante": voce["quota_concordante"],
                "numerosita_kmeans": voce["numerosita_kmeans"],
                "numerosita_gerarchico": voce["numerosita_gerarchico"],
            }
            for voce in voci
        ]
        massimo_ari = max(voci, key=lambda voce: voce["ari"])
        massimo_ami = max(voci, key=lambda voce: voce["ami"])
        riepilogo["k_ari_massimo"] = {"k": massimo_ari["k"], "ari": massimo_ari["ari"]}
        riepilogo["k_ami_massimo"] = {"k": massimo_ami["k"], "ami": massimo_ami["ami"]}

        metadati = {
            "Eseguito il (UTC)": riepilogo["eseguito_il"],
            "Commit Git": riepilogo["commit_git"],
            "K confrontati": f"da {k_min} a {k_max}",
            "Alimenti confrontati": len(dati.valori),
            "Gerarchico": f"linkage {METODO_GERARCHICO}, distanza euclidea, {descrizione_valori}",
            "K-means": (
                f"init {INIT}, n_init {n_init}, max_iter {MAX_ITER}, random_state {random_state}, "
                f"distanza euclidea, {descrizione_valori}"
            ),
            "Variabili": ", ".join(c for c in dati.valori.columns if c not in ("codice_alimento", "nome_alimento")),
            "ARI": riepilogo["indici"]["ari"],
            "AMI": riepilogo["indici"]["ami"],
            "Quota concordante": riepilogo["indici"]["quota_concordante"],
            "Lettura convenzionale": riepilogo["lettura_convenzionale"],
            "Versione scikit-learn": sklearn.__version__,
            "Verifica con partizioni_kmeans.csv": verifiche["csv_kmeans"],
            "Verifica con fusioni_clustering.csv": verifiche["csv_gerarchico"],
        }
        riepilogo["numero_fogli_excel"] = scrivi_excel(voci, matrice_ari, matrice_ami, metadati, percorsi["excel"])
        grafico_ari_ami(voci, percorsi["grafico"])

        nutrienti = _nutrienti(dati)
        valori = dati.valori[nutrienti].to_numpy(dtype=float)
        abbinamenti = abbinamenti_per_k(kmeans, gerarchico, valori)
        riepilogo["abbinamenti_per_k"] = [
            {
                "k": k,
                "coppie": [
                    {
                        "cluster_kmeans": c["cluster_kmeans"],
                        "cluster_gerarchico": c["cluster_gerarchico"],
                        "in_comune": c["in_comune"],
                        "jaccard": c["jaccard"],
                        "debole": c["debole"],
                    }
                    for c in coppie
                ],
                "numero_coppie_deboli": sum(c["debole"] for c in coppie),
            }
            for k, coppie in sorted(abbinamenti.items())
        ]
        riepilogo["numero_fogli_excel_abbinamenti"] = scrivi_excel_abbinamenti(
            abbinamenti, dati, percorsi["excel_abbinamenti"]
        )
        abbinamenti_3d = {k: coppie for k, coppie in abbinamenti.items() if k <= K_MAX_3D}
        if abbinamenti_3d:
            pagina_confronto_3d(
                abbinamenti_3d, valori, dati.valori["codice_alimento"].astype(str).tolist(),
                dati.valori["nome_alimento"].tolist(), nutrienti, percorsi["html_3d"],
                nota_valori=nota_3d,
            )
        else:
            riepilogo["percorsi"]["html_3d"] = None
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella dei risultati (default: data/analysis/macronutrienti/clustering_confronto)",
    )
    parser.add_argument(
        "--csv-kmeans", type=Path, default=CSV_KMEANS_PREDEFINITO,
        help="partizioni_kmeans.csv per il controllo delle partizioni k-means",
    )
    parser.add_argument(
        "--csv-gerarchico", type=Path, default=CSV_GERARCHICO_PREDEFINITO,
        help="fusioni_clustering.csv per il controllo delle partizioni gerarchiche",
    )
    argomenti = parser.parse_args(argv)

    riepilogo = esegui_confronto(
        carica_macronutrienti(), argomenti.cartella_output, k_min=argomenti.k_min, k_max=argomenti.k_max,
        csv_kmeans=argomenti.csv_kmeans, csv_gerarchico=argomenti.csv_gerarchico,
    )
    print(
        f"Confronto completato (K = {riepilogo['k_minimo']}..{riepilogo['k_massimo']}, "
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
