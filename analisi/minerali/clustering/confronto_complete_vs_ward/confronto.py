"""Confronto tra le partizioni gerarchiche complete e ward dei minerali con ARI e AMI per K = 2..65.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto
    python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto --k-min 2 --k-max 65 --cartella-output <dir>

Stesso procedimento del confronto k-means vs gerarchico dei macronutrienti, di
cui riusa i calcoli (ARI, AMI, quota concordante, contingenze, abbinamento
ungherese, Jaccard). Le partizioni dei due linkage sono ricalcolate dai dati
con le funzioni dell'Excel del clustering dei minerali (stessa numerazione e
stessi colori). Prima di confrontarle si verifica che:

- a ogni K ogni metodo abbia K cluster non vuoti sugli stessi alimenti;
- le composizioni coincidano con ``fusioni_clustering.csv`` di ciascun metodo,
  se esiste (altrimenti il confronto viene eseguito e la mancanza segnalata; se
  differiscono l'esecuzione si blocca).

Produce nella cartella di output (default ``data/analysis/minerali/clustering_confronto``):

- ``confronto_complete_ward_K{min}_K{max}.xlsx``: ARI e AMI per K, matrici ARI e
  AMI, tabelle di contingenza, metadati;
- ``grafici/ari_ami_per_k.png``: ARI e AMI al variare di K;
- ``abbinamenti_cluster_K{min}_K{max}.xlsx``: cluster abbinati uno accanto
  all'altro, con le medie in mg;
- ``grafici/confronto_3d_K{min}_K{max3d}.html``: pagina 3D (assi PC1–PC3 della
  PCA dei minerali) con barra laterale, solo fino a K = 16;
- ``riepilogo.json``: parametri, verifiche, indici per K, stato finale.

Le scelte statistiche sono descritte in docs/analisi_minerali/confronto_complete_ward/.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import sklearn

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
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.grafici import grafico_ari_ami
from analisi.macro.clustering.gerarchico.excel_cluster import verifica_con_csv, verifica_storia
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.minerali.clustering.confronto_complete_vs_ward.excel_abbinamenti import (
    percorso_excel as percorso_excel_abbinamenti,
    scrivi_excel_abbinamenti,
)
from analisi.minerali.clustering.confronto_complete_vs_ward.excel_confronto import (
    TITOLO as TITOLO_EXCEL,
    percorso_excel,
    scrivi_excel,
)
from analisi.minerali.clustering.confronto_complete_vs_ward.grafici_interattivi import pagina_confronto_3d
from analisi.minerali.clustering.confronto_complete_vs_ward.stati import (
    METODO_COLONNE,
    METODO_RIGHE,
    coppia_leggibile,
)
from analisi.minerali.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    percorsi_output as percorsi_gerarchico,
)
from analisi.minerali.clustering.gerarchico.excel_cluster import (
    K_MAX_PREDEFINITO as K_MAX_EXCEL,
    K_MIN_PREDEFINITO as K_MIN_EXCEL,
    costruisci_storia,
)
from analisi.minerali.pca.calcolo import esegui_pca_standardizzata
from analisi.minerali.pca.caricamento import DatiPCAMinerali, carica_dati_pca_minerali


RADICE_PROGETTO = Path(__file__).resolve().parents[4]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "minerali" / "clustering_confronto"
CSV_PREDEFINITI = {
    metodo: percorsi_gerarchico(CARTELLA_GERARCHICO / metodo)["csv_fusioni"]
    for metodo in (METODO_RIGHE, METODO_COLONNE)
}

K_MIN_PREDEFINITO = K_MIN_EXCEL
K_MAX_PREDEFINITO = K_MAX_EXCEL
K_MAX_3D = 16

CSV_ASSENTE = "assente"
CONTROLLO_NON_RICHIESTO = "non_richiesto"
TITOLO_GRAFICO = "Accordo tra linkage complete e ward (minerali standardizzati) al variare di K"


def k_max_3d(k_max) -> int:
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
        json.dump(contenuto, file_json, ensure_ascii=False, indent=2)


def partizioni_per_k(dati: DatiPCAMinerali, k_min, k_max, *, csv_per_metodo=None):
    """Ricalcola, verifica e converte in etichette le partizioni dei due linkage per K = k_min..k_max.

    Restituisce (etichette complete per K, etichette ward per K, esiti delle verifiche sui CSV).
    """
    csv_per_metodo = csv_per_metodo or {}
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    partizioni, verifiche = {}, {}
    for metodo in (METODO_RIGHE, METODO_COLONNE):
        storia, _ = costruisci_storia(dati, k_max, metodo=metodo)
        verifica_storia(storia, codici)
        percorso_csv = csv_per_metodo.get(metodo)
        verifiche[f"csv_{metodo}"] = (
            CONTROLLO_NON_RICHIESTO if percorso_csv is None else verifica_con_csv(storia, percorso_csv)
        )
        partizioni[metodo] = {
            voce["k"]: etichette_da_composizione(voce["composizione"], codici)
            for voce in storia if k_min <= voce["k"] <= k_max
        }
    return partizioni[METODO_RIGHE], partizioni[METODO_COLONNE], verifiche


def esegui_confronto(
    dati: DatiPCAMinerali, cartella_output, *, k_min=K_MIN_PREDEFINITO, k_max=K_MAX_PREDEFINITO,
    csv_per_metodo=None,
) -> dict:
    """Esegue il confronto e salva i due Excel, i due grafici e il riepilogo.

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``. Excel e grafici sono
    scritti solo se tutte le verifiche sono superate.
    """
    percorsi = percorsi_output(cartella_output, k_min, k_max)
    csv_per_metodo = csv_per_metodo or {}
    riepilogo = {
        "tipo_analisi": f"confronto gerarchico {METODO_RIGHE} vs {METODO_COLONNE}",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit_git": commit_git(),
        "k_minimo": k_min,
        "k_massimo": k_max,
        "metodi": {"righe": METODO_RIGHE, "colonne": METODO_COLONNE},
        "dati": "cinque minerali standardizzati, distanza euclidea, stessi alimenti della PCA dei minerali",
        "indici": {
            "ari": "sklearn.metrics.adjusted_rand_score",
            "ami": f"sklearn.metrics.adjusted_mutual_info_score (average_method='{METODO_AMI}')",
            "quota_concordante": "abbinamento uno a uno dei cluster con assegnazione ungherese",
        },
        "lettura_convenzionale": testo_soglie(),
        "soglia_jaccard_abbinamento_debole": SOGLIA_JACCARD_DEBOLE,
        "versione_scikit_learn": sklearn.__version__,
        "numero_alimenti_utilizzati": len(dati.valori),
        "csv_fusioni": {metodo: (None if p is None else str(p)) for metodo, p in csv_per_metodo.items()},
        "percorsi": {nome: str(p) for nome, p in percorsi.items()},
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
        complete, ward, verifiche = partizioni_per_k(dati, k_min, k_max, csv_per_metodo=csv_per_metodo)
        riepilogo["verifiche"] = verifiche
        voci = confronta_per_k(complete, ward)
        matrice_ari = matrice_indice(complete, ward, ari)
        matrice_ami = matrice_indice(complete, ward, ami)
        matrice_ari.index.name, matrice_ari.columns.name = f"K {METODO_RIGHE}", f"K {METODO_COLONNE}"
        matrice_ami.index.name, matrice_ami.columns.name = f"K {METODO_RIGHE}", f"K {METODO_COLONNE}"
        riepilogo["indici_per_k"] = [
            {
                "k": voce["k"],
                "ari": voce["ari"],
                "ami": voce["ami"],
                "interpretazione_ari": voce["interpretazione_ari"],
                "interpretazione_ami": voce["interpretazione_ami"],
                "quota_concordante": voce["quota_concordante"],
                f"numerosita_{METODO_RIGHE}": voce["numerosita_kmeans"],
                f"numerosita_{METODO_COLONNE}": voce["numerosita_gerarchico"],
            }
            for voce in voci
        ]
        massimo_ari = max(voci, key=lambda voce: voce["ari"])
        massimo_ami = max(voci, key=lambda voce: voce["ami"])
        riepilogo["k_ari_massimo"] = {"k": massimo_ari["k"], "ari": massimo_ari["ari"]}
        riepilogo["k_ami_massimo"] = {"k": massimo_ami["k"], "ami": massimo_ami["ami"]}

        metadati = {
            "Titolo": TITOLO_EXCEL,
            "Eseguito il (UTC)": riepilogo["eseguito_il"],
            "Commit Git": riepilogo["commit_git"],
            "K confrontati": f"da {k_min} a {k_max}",
            "Alimenti confrontati": len(dati.valori),
            "Righe": f"gerarchico, linkage {METODO_RIGHE}, distanza euclidea, minerali standardizzati",
            "Colonne": f"gerarchico, linkage {METODO_COLONNE}, distanza euclidea, minerali standardizzati",
            "Minerali": ", ".join(dati.minerali),
            "ARI": riepilogo["indici"]["ari"],
            "AMI": riepilogo["indici"]["ami"],
            "Quota concordante": riepilogo["indici"]["quota_concordante"],
            "Lettura convenzionale": riepilogo["lettura_convenzionale"],
            "Versione scikit-learn": sklearn.__version__,
            **{f"Verifica con fusioni_clustering.csv ({m})": verifiche[f"csv_{m}"]
               for m in (METODO_RIGHE, METODO_COLONNE)},
        }
        riepilogo["numero_fogli_excel"] = scrivi_excel(voci, matrice_ari, matrice_ami, metadati, percorsi["excel"])
        grafico_ari_ami(voci, percorsi["grafico"], titolo=TITOLO_GRAFICO)

        valori_mg = dati.valori[dati.minerali].to_numpy(dtype=float)
        abbinamenti = abbinamenti_per_k(complete, ward, valori_mg)
        riepilogo["abbinamenti_per_k"] = [
            {
                "k": k,
                "coppie": [coppia_leggibile(c) for c in coppie],
                "numero_coppie_deboli": sum(c["debole"] for c in coppie),
            }
            for k, coppie in sorted(abbinamenti.items())
        ]
        riepilogo["numero_fogli_excel_abbinamenti"] = scrivi_excel_abbinamenti(
            abbinamenti, dati, percorsi["excel_abbinamenti"]
        )
        abbinamenti_3d = {k: coppie for k, coppie in abbinamenti.items() if k <= K_MAX_3D}
        if abbinamenti_3d and len(dati.minerali) >= 3:
            pca = esegui_pca_standardizzata(valori_mg).pca
            titoli_assi = [
                f"PC{j + 1} ({pca.rapporto_varianza_spiegata[j] * 100:.1f} %)".replace(".", ",")
                for j in range(3)
            ]
            pagina_confronto_3d(
                abbinamenti_3d, pca.punteggi[:, :3], titoli_assi, valori_mg, dati.minerali,
                dati.valori["codice_alimento"].astype(str).tolist(), dati.valori["nome_alimento"].tolist(),
                percorsi["html_3d"],
            )
            riepilogo["grafico_3d"] = {
                "assi": titoli_assi,
                "nota": "punteggi PC1–PC3 della PCA dei minerali standardizzati, ricalcolati sugli stessi alimenti",
            }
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
        help="cartella dei risultati (default: data/analysis/minerali/clustering_confronto)",
    )
    for metodo in (METODO_RIGHE, METODO_COLONNE):
        parser.add_argument(
            f"--csv-{metodo}", type=Path, default=CSV_PREDEFINITI[metodo],
            help=f"fusioni_clustering.csv del linkage {metodo} per il controllo delle partizioni",
        )
    argomenti = parser.parse_args(argv)
    csv_per_metodo = {
        METODO_RIGHE: getattr(argomenti, f"csv_{METODO_RIGHE}"),
        METODO_COLONNE: getattr(argomenti, f"csv_{METODO_COLONNE}"),
    }

    riepilogo = esegui_confronto(
        carica_dati_pca_minerali(), argomenti.cartella_output, k_min=argomenti.k_min,
        k_max=argomenti.k_max, csv_per_metodo=csv_per_metodo,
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
