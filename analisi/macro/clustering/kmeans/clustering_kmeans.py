"""Clustering k-means degli alimenti non cotti su proteine, lipidi e carboidrati disponibili.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.clustering.kmeans.clustering_kmeans
    python -m analisi.macro.clustering.kmeans.clustering_kmeans --cartella-output <dir>

Usa gli stessi dati del clustering gerarchico (stesso caricamento) e, prima di
calcolare, controlla che gli alimenti coincidano con quelli di
``fusioni_clustering.csv`` del gerarchico, se il file esiste.

Produce nella cartella di output (default
``data/analysis/macronutrienti/clustering_kmeans``):

- ``partizioni_kmeans.csv``: una riga per K = 1..65 (come il gerarchico) con partizione e indicatori;
- ``errori.json``: alimenti esclusi con il motivo, per nutriente;
- ``riepilogo.json``: parametri, conteggi, statistiche, avvisi, stato finale;
- ``grafici/indicatori_{varianza,bilanciamento}.png``, K = 1..65;
- ``grafici/kmeans_3d_K2_K16.html``: grafico 3D con un cursore per K = 2..16.

L'Excel delle partizioni si genera con ``analisi.macro.clustering.kmeans.excel_cluster``.
Le scelte statistiche sono descritte in docs/analisi_macronutrienti/kmeans/.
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
from analisi.macro.clustering.gerarchico.caricamento import (
    DESCRIZIONE_MOTIVI,
    VALORE_TRACCE,
    DatiMacronutrienti,
    carica_macronutrienti,
)
from analisi.macro.clustering.gerarchico.clustering_gerarchico import (
    CARTELLA_BASE_OUTPUT as CARTELLA_GERARCHICO,
    METODO_PREDEFINITO as METODO_GERARCHICO,
    percorsi_output as percorsi_gerarchico,
    statistiche_descrittive,
)
from analisi.macro.clustering.kmeans.calcolo import (
    INIT,
    K_MAX_3D,
    K_MAX_CALCOLO,
    K_MIN_EXCEL,
    MAX_ITER,
    N_INIT,
    RANDOM_STATE,
    avvisi_varianza_non_decrescente,
    partizioni_kmeans,
)
from analisi.macro.clustering.kmeans.grafici import grafici_indicatori_kmeans
from analisi.macro.clustering.kmeans.grafici_interattivi import grafico_3d_partizioni


RADICE_PROGETTO = Path(__file__).resolve().parents[4]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "macronutrienti" / "clustering_kmeans"
CSV_GERARCHICO_PREDEFINITO = percorsi_gerarchico(CARTELLA_GERARCHICO / METODO_GERARCHICO)["csv_fusioni"]

ALIMENTI_COINCIDONO = "coincidono"
CSV_GERARCHICO_ASSENTE = "csv_gerarchico_assente"
CONTROLLO_NON_RICHIESTO = "non_richiesto"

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
    "centroidi",
    "composizione_cluster",
    "nomi_composizione_cluster",
]


class AlimentiDiversiDalGerarchicoError(ValueError):
    """Gli alimenti usati non coincidono con quelli del clustering gerarchico."""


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
        "html_3d": cartella / "grafici" / f"kmeans_3d_K{K_MIN_EXCEL}_K{K_MAX_3D}.html",
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def verifica_alimenti_gerarchico(codici, percorso_csv) -> str:
    """Confronta i codici con quelli della partizione in un cluster del gerarchico.

    Restituisce CONTROLLO_NON_RICHIESTO se ``percorso_csv`` è None,
    CSV_GERARCHICO_ASSENTE se il file non esiste, ALIMENTI_COINCIDONO se gli
    insiemi sono uguali; altrimenti solleva AlimentiDiversiDalGerarchicoError.
    """
    if percorso_csv is None:
        return CONTROLLO_NON_RICHIESTO
    percorso_csv = Path(percorso_csv)
    if not percorso_csv.is_file():
        return CSV_GERARCHICO_ASSENTE
    fusioni = pd.read_csv(percorso_csv, usecols=["numero_cluster", "nuovo_cluster"])
    riga = fusioni.loc[fusioni["numero_cluster"] == 1, "nuovo_cluster"]
    if len(riga) != 1:
        raise AlimentiDiversiDalGerarchicoError(
            f"{percorso_csv} non contiene una sola fusione finale (K = 1)."
        )
    del_gerarchico = {str(c) for c in ast.literal_eval(riga.iloc[0])}
    propri = {str(c) for c in codici}
    if propri != del_gerarchico:
        raise AlimentiDiversiDalGerarchicoError(
            f"Alimenti diversi dal gerarchico: {len(propri - del_gerarchico)} solo nel k-means, "
            f"{len(del_gerarchico - propri)} solo nel gerarchico. Rieseguire il gerarchico "
            "o verificare i dati prima di confrontare i due metodi."
        )
    return ALIMENTI_COINCIDONO


def tabella_partizioni(voci, nomi_per_codice) -> pd.DataFrame:
    """DataFrame del CSV: una riga per K, liste come testo Python leggibile con ast."""
    righe = []
    for voce in voci:
        riga = {colonna: voce[colonna] for colonna in COLONNE_CSV if colonna in voce}
        riga["nomi_composizione_cluster"] = [
            [nomi_per_codice[c] for c in cluster] for cluster in voce["composizione_cluster"]
        ]
        righe.append(riga)
    return pd.DataFrame(righe, columns=COLONNE_CSV)


def esegui_clustering(
    dati: DatiMacronutrienti, cartella_output, *, k_max=K_MAX_CALCOLO, csv_gerarchico=None,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> dict:
    """Esegue il k-means da K = 1 a ``k_max`` e salva tutti gli output.

    CSV e grafici degli indicatori coprono K = 1..``k_max`` (65 come nel
    gerarchico); il grafico 3D solo K = 2..16 (K_MAX_3D).

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    nutrienti = [c for c in dati.valori.columns if c not in ("codice_alimento", "nome_alimento")]
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    nomi = dati.valori["nome_alimento"].tolist()
    valori = dati.valori[nutrienti].to_numpy(dtype=float)

    _scrivi_json(
        percorsi["json_errori"],
        {
            "numero_alimenti_esclusi": len(dati.codici_esclusi),
            "numero_valori_problematici": len(dati.esclusi),
            "conteggio_per_motivo": dict(Counter(v["motivo"] for v in dati.esclusi)),
            "descrizione_motivi": DESCRIZIONE_MOTIVI,
            "esclusi": dati.esclusi,
        },
    )

    riepilogo = {
        "tipo_clustering": "k-means",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "parametri_kmeans": {
            "init": INIT, "n_init": n_init, "max_iter": MAX_ITER, "random_state": random_state,
            "algoritmo": "lloyd (scikit-learn)",
        },
        "k_minimo": 1,
        "k_massimo": k_max,
        "k_supporto_variazioni": k_max + 1,
        "metrica": "euclidea",
        "standardizzato": False,
        "unita": "g per 100 g di parte edibile",
        "nutrienti": nutrienti,
        "valore_tracce": VALORE_TRACCE,
        "numerazione_cluster": (
            "abbinamento uno a uno con i cluster di K − 1 per massima sovrapposizione "
            "(assegnazione ungherese); il cluster non abbinato prende il numero K"
        ),
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "categorie_escluse": list(dati.esclusi_per_categoria),
        "numero_alimenti_esclusi_per_categoria": dati.esclusi_per_categoria,
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": dict(Counter(v["motivo"] for v in dati.esclusi)),
        "statistiche_descrittive": statistiche_descrittive(dati),
        "csv_gerarchico": None if csv_gerarchico is None else str(csv_gerarchico),
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(codici) <= k_max:
        motivo = f"Servono più di {k_max} alimenti per calcolare K fino a {k_max + 1}."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        riepilogo["verifica_alimenti_gerarchico"] = verifica_alimenti_gerarchico(codici, csv_gerarchico)
        voci, supporto = partizioni_kmeans(
            valori, codici, k_max, n_init=n_init, random_state=random_state
        )
        tabella = tabella_partizioni(voci, dict(zip(codici, nomi)))
        percorsi["csv_partizioni"].parent.mkdir(parents=True, exist_ok=True)
        tabella.to_csv(percorsi["csv_partizioni"], index=False, encoding="utf-8")

        riepilogo["varianza_totale"] = float(voci[0]["varianza_totale"])
        riepilogo["scomposizione_varianza_verificata"] = True
        riepilogo["varianza_intracluster_k_supporto"] = float(supporto["varianza_intracluster"])
        riepilogo["scarto_relativo_inerzia_massimo"] = float(
            max(abs(v["scarto_relativo_inerzia"]) for v in [*voci, supporto])
        )
        riepilogo["avvisi"] = avvisi_varianza_non_decrescente(voci, supporto)
        riepilogo["indicatori_per_k"] = [
            {
                "k": v["numero_cluster"],
                "varianza_intracluster": v["varianza_intracluster"],
                "r2": v["r2"],
                "alimenti_che_cambiano_cluster": v["alimenti_che_cambiano_cluster"],
                "numero_osservazioni_per_cluster": v["numero_osservazioni_per_cluster"],
            }
            for v in voci
        ]

        grafici_indicatori_kmeans(tabella, percorsi["grafici"], k_max)
        grafico_3d_partizioni(
            [v for v in voci if K_MIN_EXCEL <= v["numero_cluster"] <= K_MAX_3D],
            valori, codici, nomi, nutrienti,
            percorsi["html_3d"],
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella dei risultati (default: data/analysis/macronutrienti/clustering_kmeans)",
    )
    parser.add_argument(
        "--k-max", type=int, default=K_MAX_CALCOLO,
        help="K massimo di calcolo, CSV e grafici degli indicatori (default: 65, come il gerarchico)",
    )
    parser.add_argument(
        "--csv-gerarchico", type=Path, default=CSV_GERARCHICO_PREDEFINITO,
        help="fusioni_clustering.csv del gerarchico per il controllo degli alimenti",
    )
    argomenti = parser.parse_args(argv)

    dati = carica_macronutrienti()
    riepilogo = esegui_clustering(
        dati, argomenti.cartella_output, k_max=argomenti.k_max, csv_gerarchico=argomenti.csv_gerarchico,
    )
    print(
        f"K-means completato (K = 1..{riepilogo['k_massimo']}): "
        f"{riepilogo['numero_alimenti_utilizzati']} alimenti, "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati, "
        f"{riepilogo['numero_alimenti_cotti_esclusi']} cotti esclusi, "
        f"{sum(riepilogo['numero_alimenti_esclusi_per_categoria'].values())} esclusi per categoria. "
        f"Controllo alimenti con il gerarchico: {riepilogo['verifica_alimenti_gerarchico']}. "
        f"Output in {argomenti.cartella_output}"
    )
    for avviso in riepilogo["avvisi"]:
        print(f"ATTENZIONE: {avviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
