"""Clustering k-means dei macronutrienti standardizzati (proteine, lipidi, carboidrati disponibili).

Stessi alimenti, parametri (k-means++, n_init 50, random_state 42), numerazione
dei cluster e indicatori del k-means in grammi, sui valori standardizzati del
gerarchico standardizzato. Prima di calcolare controlla che gli alimenti
coincidano con quelli di ``fusioni_clustering.csv`` del gerarchico
standardizzato (complete), se il file esiste.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.clustering_kmeans

Produce nella cartella di output (default
``data/analysis/macronutrienti/standardizzato/clustering_kmeans``):

- ``partizioni_kmeans.csv``: una riga per K = 1..65 con partizione e indicatori (centroidi in z);
- ``errori.json``, ``riepilogo.json``;
- ``grafici/indicatori_{varianza,bilanciamento}.png``, K = 1..65;
- ``grafici/kmeans_3d_K2_K16.html``: grafico 3D dei valori standardizzati con un cursore per K;
- ``partizioni/composizione_cluster_K2_K65_kmeans.xlsx`` (salvo ``--senza-excel``).

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/standardizzato/.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from analisi.comune.output import percorsi_leggibili, scrivi_json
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
from analisi.macro.clustering.kmeans.clustering_kmeans import (
    percorsi_output,
    tabella_partizioni,
    verifica_alimenti_gerarchico,
)
from analisi.macro.clustering.kmeans.grafici import grafici_indicatori_kmeans
from analisi.macro.clustering.kmeans.grafici_interattivi import grafico_3d_partizioni
from analisi.macro.standardizzato.caricamento import (
    CARTELLA_BASE_OUTPUT,
    DatiMacroStandardizzati,
    carica_macro_standardizzati,
)
from analisi.macro.standardizzato.clustering_gerarchico import (
    CARTELLA_BASE_GERARCHICO,
    METODO_PREDEFINITO as METODO_GERARCHICO,
    percorsi_output as percorsi_gerarchico,
)
from analisi.macro.standardizzato.comune import NOTA_3D, riepilogo_dati, scrivi_errori


CARTELLA_KMEANS = CARTELLA_BASE_OUTPUT / "clustering_kmeans"
CSV_GERARCHICO_PREDEFINITO = percorsi_gerarchico(CARTELLA_BASE_GERARCHICO / METODO_GERARCHICO)["csv_fusioni"]
TITOLO_3D = "Clustering k-means dei macronutrienti standardizzati"

__all__ = ["CARTELLA_KMEANS", "CSV_GERARCHICO_PREDEFINITO", "esegui_clustering", "percorsi_output"]


def esegui_clustering(
    dati: DatiMacroStandardizzati, cartella_output, *, k_max=K_MAX_CALCOLO, csv_gerarchico=None,
    n_init=N_INIT, random_state=RANDOM_STATE,
) -> dict:
    """Esegue il k-means da K = 1 a ``k_max`` sui valori standardizzati e salva gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    codici = dati.codici
    nomi = dati.nomi
    conteggi = scrivi_errori(dati, percorsi["json_errori"])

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
        **riepilogo_dati(dati, conteggi),
        "numerazione_cluster": (
            "abbinamento uno a uno con i cluster di K − 1 per massima sovrapposizione "
            "(assegnazione ungherese); il cluster non abbinato prende il numero K"
        ),
        "nota_centroidi": "centroidi nel CSV sui valori standardizzati (z), nell'ordine dei nutrienti",
        "csv_gerarchico": None if csv_gerarchico is None else str(csv_gerarchico),
        "percorsi": percorsi_leggibili(percorsi),
    }

    def chiudi(stato, motivo=None):
        scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(codici) <= k_max:
        motivo = f"Servono più di {k_max} alimenti per calcolare K fino a {k_max + 1}."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        riepilogo["verifica_alimenti_gerarchico"] = verifica_alimenti_gerarchico(codici, csv_gerarchico)
        voci, supporto = partizioni_kmeans(
            dati.standardizzati, codici, k_max, n_init=n_init, random_state=random_state,
        )
        tabella = tabella_partizioni(voci, dict(zip(codici, nomi)))
        percorsi["csv_partizioni"].parent.mkdir(parents=True, exist_ok=True)
        tabella.to_csv(percorsi["csv_partizioni"], index=False, encoding="utf-8")

        riepilogo["varianza_totale"] = float(voci[0]["varianza_totale"])
        riepilogo["nota_varianza"] = (
            "varianze sui valori standardizzati con divisore n: la varianza totale è "
            "(n − 1) / n × numero di nutrienti"
        )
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
            dati.standardizzati, codici, nomi, dati.variabili_z, percorsi["html_3d"],
            titolo=TITOLO_3D, nota_valori=NOTA_3D,
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_KMEANS,
        help="cartella dei risultati (default: data/analysis/macronutrienti/standardizzato/clustering_kmeans)",
    )
    parser.add_argument("--k-max", type=int, default=K_MAX_CALCOLO,
                        help="K massimo di calcolo, CSV e grafici degli indicatori (default: 65)")
    parser.add_argument(
        "--csv-gerarchico", type=Path, default=CSV_GERARCHICO_PREDEFINITO,
        help="fusioni_clustering.csv del gerarchico standardizzato per il controllo degli alimenti",
    )
    parser.add_argument("--senza-excel", action="store_true", help="non genera l'Excel delle partizioni")
    argomenti = parser.parse_args(argv)

    dati = carica_macro_standardizzati()
    riepilogo = esegui_clustering(
        dati, argomenti.cartella_output, k_max=argomenti.k_max, csv_gerarchico=argomenti.csv_gerarchico,
    )
    print(
        f"K-means standardizzato completato (K = 1..{riepilogo['k_massimo']}): "
        f"{riepilogo['numero_alimenti_utilizzati']} alimenti. "
        f"Controllo alimenti con il gerarchico: {riepilogo['verifica_alimenti_gerarchico']}. "
        f"Output in {argomenti.cartella_output}"
    )
    for avviso in riepilogo["avvisi"]:
        print(f"ATTENZIONE: {avviso}")
    if not argomenti.senza_excel:
        from analisi.macro.standardizzato.excel_kmeans import genera_excel

        esito = genera_excel(dati, argomenti.cartella_output)
        print(f"Excel generato: {esito.percorso} ({esito.numero_fogli} fogli).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
