"""Confronto tra le partizioni k-means e gerarchiche delle chiavi (embedding) per K = 2..65.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.semantica.confronto_kmeans_vs_gerarchico.confronto
    python -m analisi.semantica.confronto_kmeans_vs_gerarchico.confronto --metodo average --k-max 30

Le partizioni dei due metodi sono ricalcolate dagli embedding con le funzioni e
i parametri degli Excel già esistenti (stessa numerazione e stessi colori):
``costruisci_partizioni`` del k-means semantico e ``costruisci_storia`` del
gerarchico semantico. Prima di confrontarle si verifica che:

- a ogni K ogni metodo abbia K cluster non vuoti sulle stesse chiavi;
- le composizioni coincidano con ``partizioni_kmeans.csv`` e con
  ``fusioni_clustering.csv`` del gerarchico, se esistono (altrimenti il confronto
  viene eseguito e la mancanza segnalata; se differiscono l'esecuzione si blocca).

Indici: ARI, AMI e quota concordante (come nei macronutrienti), più W, R² e
silhouette coseno dei due metodi per K.

Produce nella cartella di output (default
``data/analysis/semantica/clustering_confronto/<metodo>``):

- ``confronto_kmeans_gerarchico_K{min}_K{max}.xlsx``: indici per K, matrici ARI
  e AMI, tabelle di contingenza, metadati;
- ``abbinamenti_cluster_K{min}_K{max}.xlsx``: cluster abbinati dall'assegnazione
  ungherese uno accanto all'altro, con riepilogo delle coppie;
- ``grafici/ari_ami_per_k.png`` e ``grafici/qualita_per_k.png``;
- ``riepilogo.json``: parametri, verifiche, indici per K, avvisi, stato finale.

Nessun grafico 3D. Le scelte sono descritte in docs/analisi_semantica/confronto_kmeans_gerarchico/.
"""

from __future__ import annotations

import argparse
import json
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
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto import commit_git
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_confronto import testo_soglie
from analisi.macro.clustering.gerarchico import excel_cluster as excel_gerarchico_macro
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.macro.clustering.kmeans.calcolo import (
    INIT,
    K_MAX_EXCEL,
    K_MIN_EXCEL,
    MAX_ITER,
    N_INIT,
    RANDOM_STATE,
)
from analisi.semantica.clustering_gerarchico import excel_cluster as excel_gerarchico
from analisi.semantica.clustering_gerarchico.calcolo import METODI_COSENO
from analisi.semantica.clustering_gerarchico.caricamento import DatiEmbeddingChiavi, carica_embedding_chiavi
from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    METODO_PREDEFINITO,
)
from analisi.semantica.clustering_kmeans import excel_cluster as excel_kmeans
from analisi.semantica.clustering_kmeans.clustering_kmeans import (
    CARTELLA_BASE_OUTPUT as CARTELLA_KMEANS,
    METRICA,
)
from analisi.semantica.confronto_kmeans_vs_gerarchico.calcolo import (
    METRICA_SILHOUETTE,
    avvisi_qualita,
    qualita_per_k,
)
from analisi.semantica.confronto_kmeans_vs_gerarchico.excel_abbinamenti import (
    percorso_excel as percorso_excel_abbinamenti,
    scrivi_excel_abbinamenti,
)
from analisi.semantica.confronto_kmeans_vs_gerarchico.excel_confronto import percorso_excel, scrivi_excel
from analisi.semantica.confronto_kmeans_vs_gerarchico.grafici import grafico_ari_ami_semantico, grafico_qualita
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "semantica" / "clustering_confronto"
CSV_KMEANS_PREDEFINITO = CARTELLA_KMEANS / "partizioni_kmeans.csv"

K_MIN_PREDEFINITO = K_MIN_EXCEL
K_MAX_PREDEFINITO = K_MAX_EXCEL

CSV_COINCIDE = "coincide"
CSV_ASSENTE = "assente"
CONTROLLO_NON_RICHIESTO = "non_richiesto"


def csv_gerarchico_predefinito(metodo) -> Path:
    return CARTELLA_GERARCHICO / metodo / "fusioni_clustering.csv"


def percorsi_output(cartella, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "excel": percorso_excel(cartella, k_min, k_max),
        "excel_abbinamenti": percorso_excel_abbinamenti(cartella, k_min, k_max),
        "grafico_ari_ami": cartella / "grafici" / "ari_ami_per_k.png",
        "grafico_qualita": cartella / "grafici" / "qualita_per_k.png",
        "json_riepilogo": cartella / "riepilogo.json",
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def _verifica_csv(funzione, voci, percorso_csv) -> str:
    if percorso_csv is None:
        return CONTROLLO_NON_RICHIESTO
    return funzione(voci, percorso_csv)


def partizioni_per_k(
    dati: DatiEmbeddingChiavi, k_min, k_max, *, metodo=METODO_PREDEFINITO,
    n_init=N_INIT, random_state=RANDOM_STATE, csv_kmeans=None, csv_gerarchico=None,
):
    """Ricalcola, verifica e converte in etichette le partizioni dei due metodi per K = k_min..k_max.

    Restituisce (etichette k-means per K, etichette gerarchico per K, esiti delle verifiche sui CSV).
    """
    etichette = dati.etichette
    voci_kmeans = excel_kmeans.costruisci_partizioni(dati, k_max, n_init=n_init, random_state=random_state)
    excel_kmeans.verifica_partizioni(voci_kmeans, etichette)
    storia = excel_gerarchico.costruisci_storia(dati, k_max, metodo=metodo)
    excel_gerarchico_macro.verifica_storia(storia, etichette)
    verifiche = {
        "csv_kmeans": _verifica_csv(excel_kmeans.verifica_con_csv, voci_kmeans, csv_kmeans),
        "csv_gerarchico": _verifica_csv(excel_gerarchico_macro.verifica_con_csv, storia, csv_gerarchico),
    }
    kmeans = {
        voce["numero_cluster"]: etichette_da_composizione(voce["composizione_cluster"], etichette)
        for voce in voci_kmeans if k_min <= voce["numero_cluster"] <= k_max
    }
    gerarchico = {
        voce["k"]: etichette_da_composizione(voce["composizione"], etichette)
        for voce in storia if k_min <= voce["k"] <= k_max
    }
    return kmeans, gerarchico, verifiche


def esegui_confronto(
    dati: DatiEmbeddingChiavi, cartella_output, *, metodo=METODO_PREDEFINITO,
    k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO, csv_kmeans=None, csv_gerarchico=None,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> dict:
    """Esegue il confronto e salva i due Excel, i due grafici e il riepilogo.

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``. Excel e grafici sono
    scritti solo se tutte le verifiche sono superate.
    """
    percorsi = percorsi_output(cartella_output, k_min, k_max)
    riepilogo = {
        "tipo_analisi": "confronto k-means vs gerarchico sulle chiavi (embedding)",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit_git": commit_git(),
        "k_minimo": k_min,
        "k_massimo": k_max,
        "metodo_gerarchico": metodo,
        "metrica_gerarchico": "coseno (distanza = 1 − similarità coseno)",
        "metrica_kmeans": METRICA,
        "parametri_kmeans": {
            "init": INIT, "n_init": n_init, "max_iter": MAX_ITER, "random_state": random_state,
        },
        "indici": {
            "ari": "sklearn.metrics.adjusted_rand_score",
            "ami": f"sklearn.metrics.adjusted_mutual_info_score (average_method='{METODO_AMI}')",
            "quota_concordante": "abbinamento uno a uno dei cluster con assegnazione ungherese",
            "w_r2": "varianza intracluster e R² sui vettori a norma 1",
            "silhouette": f"sklearn.metrics.silhouette_score (metric='{METRICA_SILHOUETTE}')",
        },
        "lettura_convenzionale": testo_soglie(),
        "soglia_jaccard_abbinamento_debole": SOGLIA_JACCARD_DEBOLE,
        "versione_scikit_learn": sklearn.__version__,
        "modello_embedding": dati.modello,
        "digest_modello": dati.digest_modello,
        "numero_chiavi_utilizzate": len(dati.etichette),
        "csv_kmeans": None if csv_kmeans is None else str(csv_kmeans),
        "csv_gerarchico": None if csv_gerarchico is None else str(csv_gerarchico),
        "percorsi": {nome: str(p) for nome, p in percorsi.items()},
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    for nome, valore in (("k_min", k_min), ("k_max", k_max)):
        if isinstance(valore, bool) or not isinstance(valore, int):
            motivo = f"{nome} deve essere un intero."
            chiudi("non_eseguito", motivo)
            raise ValueError(motivo)
    if metodo not in METODI_COSENO:
        motivo = f"metodo {metodo!r} non ammesso con la distanza coseno: " + ", ".join(sorted(METODI_COSENO))
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    limite = min(len(PALETTE), len(dati.etichette) - 1)
    if not 2 <= k_min <= k_max <= limite:
        motivo = f"Serve 2 <= k_min <= k_max <= {limite} (colori disponibili e chiavi − 1)."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        kmeans, gerarchico, verifiche = partizioni_per_k(
            dati, k_min, k_max, metodo=metodo, n_init=n_init, random_state=random_state,
            csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico,
        )
        riepilogo["verifiche"] = verifiche
        voci = confronta_per_k(kmeans, gerarchico)
        qualita = qualita_per_k(dati.vettori, kmeans, gerarchico)
        matrice_ari = matrice_indice(kmeans, gerarchico, ari)
        matrice_ami = matrice_indice(kmeans, gerarchico, ami)
        per_k = {q["k"]: q for q in qualita}
        riepilogo["indici_per_k"] = [
            {
                "k": voce["k"],
                "ari": voce["ari"],
                "ami": voce["ami"],
                "interpretazione_ari": voce["interpretazione_ari"],
                "interpretazione_ami": voce["interpretazione_ami"],
                "quota_concordante": voce["quota_concordante"],
                **{c: v for c, v in per_k[voce["k"]].items() if c != "k"},
                "numerosita_kmeans": voce["numerosita_kmeans"],
                "numerosita_gerarchico": voce["numerosita_gerarchico"],
            }
            for voce in voci
        ]
        riepilogo["avvisi"] = avvisi_qualita(qualita)
        for chiave, elenco in (("ari", voci), ("ami", voci), ("silhouette_kmeans", qualita),
                               ("silhouette_gerarchico", qualita)):
            migliore = max(elenco, key=lambda v: v[chiave])
            riepilogo[f"k_{chiave}_massimo"] = {"k": migliore["k"], chiave: migliore[chiave]}

        metadati = {
            "Eseguito il (UTC)": riepilogo["eseguito_il"],
            "Commit Git": riepilogo["commit_git"],
            "K confrontati": f"da {k_min} a {k_max}",
            "Chiavi confrontate": len(dati.etichette),
            "Modello degli embedding": f"{dati.modello} ({dati.digest_modello})",
            "Gerarchico": f"linkage {metodo}, distanza coseno, vettori a norma 1",
            "K-means": (
                f"init {INIT}, n_init {n_init}, max_iter {MAX_ITER}, random_state {random_state}, "
                f"distanza {METRICA}"
            ),
            "ARI": riepilogo["indici"]["ari"],
            "AMI": riepilogo["indici"]["ami"],
            "Quota concordante": riepilogo["indici"]["quota_concordante"],
            "W e R²": riepilogo["indici"]["w_r2"],
            "Silhouette": riepilogo["indici"]["silhouette"],
            "Lettura convenzionale": riepilogo["lettura_convenzionale"],
            "Versione scikit-learn": sklearn.__version__,
            "Verifica con partizioni_kmeans.csv": verifiche["csv_kmeans"],
            "Verifica con fusioni_clustering.csv": verifiche["csv_gerarchico"],
            "Avvisi": "; ".join(riepilogo["avvisi"]) or "nessuno",
        }
        riepilogo["numero_fogli_excel"] = scrivi_excel(
            voci, qualita, matrice_ari, matrice_ami, metadati, percorsi["excel"], metodo=metodo,
        )
        grafico_ari_ami_semantico(voci, percorsi["grafico_ari_ami"], metodo=metodo)
        grafico_qualita(qualita, percorsi["grafico_qualita"], metodo=metodo)

        abbinamenti = abbinamenti_per_k(kmeans, gerarchico, dati.vettori)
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
            abbinamenti, dati, percorsi["excel_abbinamenti"], metodo=metodo,
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--metodo", default=METODO_PREDEFINITO,
                        help="linkage del gerarchico: " + ", ".join(sorted(METODI_COSENO)) + " (default: complete)")
    parser.add_argument("--k-min", type=int, default=K_MIN_PREDEFINITO)
    parser.add_argument("--k-max", type=int, default=K_MAX_PREDEFINITO)
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO)
    parser.add_argument(
        "--cartella-output", type=Path, default=None,
        help="cartella dei risultati (default: data/analysis/semantica/clustering_confronto/<metodo>)",
    )
    parser.add_argument("--csv-kmeans", type=Path, default=CSV_KMEANS_PREDEFINITO,
                        help="partizioni_kmeans.csv per il controllo delle partizioni k-means")
    parser.add_argument("--csv-gerarchico", type=Path, default=None,
                        help="fusioni_clustering.csv del gerarchico (default: quello del metodo)")
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_BASE_OUTPUT / argomenti.metodo
    csv_gerarchico = argomenti.csv_gerarchico or csv_gerarchico_predefinito(argomenti.metodo)

    riepilogo = esegui_confronto(
        carica_embedding_chiavi(modello=argomenti.modello), cartella, metodo=argomenti.metodo,
        k_min=argomenti.k_min, k_max=argomenti.k_max,
        csv_kmeans=argomenti.csv_kmeans, csv_gerarchico=csv_gerarchico,
    )
    print(
        f"Confronto semantico completato (K = {riepilogo['k_minimo']}..{riepilogo['k_massimo']}, "
        f"{riepilogo['numero_chiavi_utilizzate']} chiavi, gerarchico {riepilogo['metodo_gerarchico']}). "
        f"ARI massimo {riepilogo['k_ari_massimo']['ari']:.3f} a K = {riepilogo['k_ari_massimo']['k']}; "
        f"AMI massimo {riepilogo['k_ami_massimo']['ami']:.3f} a K = {riepilogo['k_ami_massimo']['k']}. "
        f"Output in {cartella}"
    )
    for nome, esito in riepilogo["verifiche"].items():
        if esito == CSV_ASSENTE:
            print(f"ATTENZIONE: {nome} assente, confronto con le partizioni salvate non eseguito.")
    for avviso in riepilogo["avvisi"]:
        print(f"ATTENZIONE: {avviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
