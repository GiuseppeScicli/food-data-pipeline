"""Clustering k-means delle chiavi degli alimenti sui loro embedding a norma 1.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.semantica.clustering_kmeans.clustering_kmeans
    python -m analisi.semantica.clustering_kmeans.clustering_kmeans --k-max 30 --cartella-output <dir>

Usa gli stessi embedding del clustering gerarchico semantico (stesso caricamento)
e, prima di calcolare, controlla che le chiavi coincidano con quelle di
``fusioni_clustering.csv`` del gerarchico, se il file esiste.

Produce nella cartella di output (default ``data/analysis/semantica/clustering_kmeans``):

- ``partizioni_kmeans.csv``: una riga per K = 1..65 con partizione e indicatori;
- ``errori.json``: chiavi escluse con il motivo;
- ``riepilogo.json``: parametri, conteggi, avvisi, partizioni con indicatori per cluster, stato finale;
- ``grafici/indicatori_{varianza,bilanciamento}.png``, K = 1..65.

Nessun grafico 3D: le 2560 dimensioni degli embedding non hanno assi interpretabili.
L'Excel delle partizioni si genera con ``analisi.semantica.clustering_kmeans.excel_cluster``.
Le scelte sono descritte in docs/analisi_semantica/clustering_kmeans/.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from analisi.comune.output import percorsi_relativi
from analisi.macro.clustering.kmeans.calcolo import (
    INIT,
    K_MAX_CALCOLO,
    MAX_ITER,
    N_INIT,
    RANDOM_STATE,
    avvisi_varianza_non_decrescente,
)
from analisi.macro.clustering.kmeans.grafici import grafici_indicatori_kmeans
from analisi.semantica.clustering_gerarchico.caricamento import (
    DESCRIZIONE_MOTIVI,
    DatiEmbeddingChiavi,
    carica_embedding_chiavi,
)
from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    METODO_PREDEFINITO as METODO_GERARCHICO,
    percorsi_output as percorsi_gerarchico,
)
from analisi.semantica.clustering_kmeans.calcolo import indicatori_partizione, partizioni_kmeans_chiavi
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "semantica" / "clustering_kmeans"
CSV_GERARCHICO_PREDEFINITO = percorsi_gerarchico(CARTELLA_GERARCHICO / METODO_GERARCHICO)["csv_fusioni"]

CHIAVI_COINCIDONO = "coincidono"
CSV_GERARCHICO_ASSENTE = "csv_gerarchico_assente"
CONTROLLO_NON_RICHIESTO = "non_richiesto"

METRICA = "euclidea su vettori a norma 1"
NOTA_METRICA = (
    "Con vettori a norma 1, ||x_i − x_j||² = 2(1 − cos(x_i, x_j)) e l'obiettivo W del k-means "
    "dipende solo dalle similarità coseno tra le chiavi (stesso W del gerarchico semantico). "
    "Non è lo spherical k-means: i centroidi sono medie e non vengono rinormalizzati."
)

COLONNE_CSV = [
    "numero_cluster",
    "varianza_intracluster",
    "variazione_assoluta_varianza_intracluster",
    "variazione_percentuale_varianza_intracluster",
    "varianza_tra_cluster",
    "varianza_totale",
    "r2",
    "inerzia_kmeans",
    "scarto_relativo_inerzia",
    "iterazioni_kmeans",
    "alimenti_che_cambiano_cluster",
    "numero_osservazioni_per_cluster",
    "numero_medio_osservazioni_cluster",
    "deviazione_standard_osservazioni_cluster",
    "numero_minimo_osservazioni_cluster",
    "numero_massimo_osservazioni_cluster",
    "coefficiente_variazione_osservazioni_cluster",
    "rapporto_massimo_minimo_osservazioni_cluster",
    "origine_cluster",
    "numero_alimenti_per_cluster",
    "similarita_media_per_cluster",
    "rappresentante_per_cluster",
    "composizione_cluster",
    "nomi_composizione_cluster",
]
# Nel CSV la colonna del k-means macro "alimenti_che_cambiano_cluster" conta le chiavi.
RINOMINA_CSV = {"alimenti_che_cambiano_cluster": "chiavi_che_cambiano_cluster"}


class ChiaviDiverseDalGerarchicoError(ValueError):
    """Le chiavi usate non coincidono con quelle del clustering gerarchico semantico."""


def percorsi_output(cartella) -> dict:
    cartella = Path(cartella)
    return {
        "csv_partizioni": cartella / "partizioni_kmeans.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "grafici": {
            "varianza": cartella / "grafici" / "indicatori_varianza.png",
            "bilanciamento": cartella / "grafici" / "indicatori_bilanciamento.png",
        },
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def verifica_chiavi_gerarchico(etichette, percorso_csv) -> str:
    """Confronta le chiavi con quelle della partizione in un cluster del gerarchico semantico.

    Restituisce CONTROLLO_NON_RICHIESTO se ``percorso_csv`` è None,
    CSV_GERARCHICO_ASSENTE se il file non esiste, CHIAVI_COINCIDONO se gli
    insiemi sono uguali; altrimenti solleva ChiaviDiverseDalGerarchicoError.
    """
    if percorso_csv is None:
        return CONTROLLO_NON_RICHIESTO
    percorso_csv = Path(percorso_csv)
    if not percorso_csv.is_file():
        return CSV_GERARCHICO_ASSENTE
    fusioni = pd.read_csv(percorso_csv, usecols=["numero_cluster", "nuovo_cluster"])
    riga = fusioni.loc[fusioni["numero_cluster"] == 1, "nuovo_cluster"]
    if len(riga) != 1:
        raise ChiaviDiverseDalGerarchicoError(f"{percorso_csv} non contiene una sola fusione finale (K = 1).")
    del_gerarchico = {str(c) for c in ast.literal_eval(riga.iloc[0])}
    proprie = {str(e) for e in etichette}
    if proprie != del_gerarchico:
        raise ChiaviDiverseDalGerarchicoError(
            f"Chiavi diverse dal gerarchico: {len(proprie - del_gerarchico)} solo nel k-means, "
            f"{len(del_gerarchico - proprie)} solo nel gerarchico. Rieseguire il gerarchico "
            "semantico o verificare gli embedding prima di confrontare i due metodi."
        )
    return CHIAVI_COINCIDONO


def tabella_partizioni(voci, dati: DatiEmbeddingChiavi) -> tuple[pd.DataFrame, list[list[dict]]]:
    """DataFrame del CSV (liste come testo Python leggibile con ast) e indicatori per cluster di ogni K."""
    nomi = dati.nomi_per_etichetta
    righe, indicatori_per_k = [], []
    for voce in voci:
        indicatori = indicatori_partizione(voce["composizione_cluster"], dati)
        indicatori_per_k.append(indicatori)
        riga = {colonna: voce[colonna] for colonna in COLONNE_CSV if colonna in voce}
        riga["numero_alimenti_per_cluster"] = [c["numero_alimenti"] for c in indicatori]
        riga["similarita_media_per_cluster"] = [c["similarita_media"] for c in indicatori]
        riga["rappresentante_per_cluster"] = [c["rappresentante"] for c in indicatori]
        riga["nomi_composizione_cluster"] = [[nomi[e] for e in cluster] for cluster in voce["composizione_cluster"]]
        righe.append(riga)
    return pd.DataFrame(righe, columns=COLONNE_CSV), indicatori_per_k


def esegui_clustering(
    dati: DatiEmbeddingChiavi, cartella_output, *, k_max=K_MAX_CALCOLO, csv_gerarchico=None,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> dict:
    """Esegue il k-means da K = 1 a ``k_max`` e salva tutti gli output.

    ``k_max`` è limitato al numero di chiavi − 1 (serve anche la partizione in
    K max + 1 cluster per la variazione di W). Restituisce il riepilogo scritto in
    ``riepilogo.json``, scritto anche in caso di errore con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    etichette = dati.etichette

    _scrivi_json(
        percorsi["json_errori"],
        {
            "numero_chiavi_escluse": len(dati.escluse),
            "numero_alimenti_delle_chiavi_escluse": sum(v["numero_alimenti"] for v in dati.escluse),
            "conteggio_per_motivo": dict(Counter(v["motivo"] for v in dati.escluse)),
            "descrizione_motivi": DESCRIZIONE_MOTIVI,
            "escluse": dati.escluse,
        },
    )

    riepilogo = {
        "tipo_clustering": "k-means",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "parametri_kmeans": {
            "init": INIT, "n_init": n_init, "max_iter": MAX_ITER, "random_state": random_state,
            "algoritmo": "lloyd (scikit-learn)",
        },
        "metrica": METRICA,
        "nota_metrica": NOTA_METRICA,
        "oggetto": "chiavi degli alimenti (un embedding per chiave, peso uguale per ogni chiave)",
        "modello_embedding": dati.modello,
        "digest_modello": dati.digest_modello,
        "dimensione_embedding": int(dati.vettori.shape[1]) if dati.vettori.size else None,
        "normalizzazione": "L2 (norma 1 per vettore)",
        "numerazione_cluster": (
            "abbinamento uno a uno con i cluster di K − 1 per massima sovrapposizione "
            "(assegnazione ungherese); il cluster non abbinato prende il numero K"
        ),
        "k_minimo": 1,
        "k_massimo_richiesto": k_max,
        "numero_chiavi_catalogo": dati.numero_chiavi_catalogo,
        "numero_chiavi_escluse": len(dati.escluse),
        "numero_chiavi_utilizzate": len(etichette),
        "numero_alimenti_coperti": int(dati.chiavi["numero_alimenti"].sum()),
        "esclusi_per_motivo": dict(Counter(v["motivo"] for v in dati.escluse)),
        "csv_gerarchico": None if csv_gerarchico is None else str(csv_gerarchico),
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if isinstance(k_max, bool) or not isinstance(k_max, int) or k_max < 2:
        motivo = "k_max deve essere un intero almeno pari a 2."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    if len(etichette) < 3:
        motivo = "Servono almeno tre chiavi con embedding (K fino a 2 più la partizione di supporto)."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    k_effettivo = min(k_max, len(etichette) - 1)
    riepilogo["k_massimo"] = k_effettivo
    riepilogo["k_supporto_variazioni"] = k_effettivo + 1

    try:
        riepilogo["verifica_chiavi_gerarchico"] = verifica_chiavi_gerarchico(etichette, csv_gerarchico)
        voci, supporto = partizioni_kmeans_chiavi(
            dati.vettori, etichette, k_effettivo, n_init=n_init, random_state=random_state,
        )
        tabella, indicatori_per_k = tabella_partizioni(voci, dati)
        percorsi["csv_partizioni"].parent.mkdir(parents=True, exist_ok=True)
        tabella.rename(columns=RINOMINA_CSV).to_csv(percorsi["csv_partizioni"], index=False, encoding="utf-8")

        riepilogo["varianza_totale"] = float(voci[0]["varianza_totale"])
        riepilogo["scomposizione_varianza_verificata"] = True
        riepilogo["varianza_intracluster_k_supporto"] = float(supporto["varianza_intracluster"])
        riepilogo["scarto_relativo_inerzia_massimo"] = float(
            max(abs(v["scarto_relativo_inerzia"]) for v in [*voci, supporto])
        )
        riepilogo["avvisi"] = avvisi_varianza_non_decrescente(voci, supporto)
        riepilogo["partizioni"] = [
            {
                "k": voce["numero_cluster"],
                "varianza_intracluster": voce["varianza_intracluster"],
                "r2": voce["r2"],
                "iterazioni_kmeans": voce["iterazioni_kmeans"],
                "chiavi_che_cambiano_cluster": voce["alimenti_che_cambiano_cluster"],
                "cluster": indicatori,
            }
            for voce, indicatori in zip(voci, indicatori_per_k)
        ]

        grafici_indicatori_kmeans(tabella, percorsi["grafici"], k_effettivo)
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella dei risultati (default: data/analysis/semantica/clustering_kmeans)",
    )
    parser.add_argument(
        "--k-max", type=int, default=K_MAX_CALCOLO,
        help=f"K massimo di calcolo, CSV e grafici (default: {K_MAX_CALCOLO}, come il gerarchico)",
    )
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO,
                        help=f"modello degli embedding (default: {MODELLO_PREDEFINITO})")
    parser.add_argument(
        "--csv-gerarchico", type=Path, default=CSV_GERARCHICO_PREDEFINITO,
        help="fusioni_clustering.csv del gerarchico semantico per il controllo delle chiavi",
    )
    argomenti = parser.parse_args(argv)

    dati = carica_embedding_chiavi(modello=argomenti.modello)
    riepilogo = esegui_clustering(
        dati, argomenti.cartella_output, k_max=argomenti.k_max, csv_gerarchico=argomenti.csv_gerarchico,
    )
    print(
        f"K-means semantico completato (K = 1..{riepilogo['k_massimo']}): "
        f"{riepilogo['numero_chiavi_utilizzate']} chiavi ({riepilogo['numero_alimenti_coperti']} alimenti), "
        f"{riepilogo['numero_chiavi_escluse']} escluse. "
        f"Controllo chiavi con il gerarchico: {riepilogo['verifica_chiavi_gerarchico']}. "
        f"Output in {argomenti.cartella_output}"
    )
    for avviso in riepilogo["avvisi"]:
        print(f"ATTENZIONE: {avviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
