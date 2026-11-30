"""Clustering gerarchico delle chiavi degli alimenti sui loro embedding, con distanza coseno.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.semantica.clustering_gerarchico.clustering_gerarchico
    python -m analisi.semantica.clustering_gerarchico.clustering_gerarchico --metodo average --k-max 30

Produce nella cartella di output (default
``data/analysis/semantica/clustering_gerarchico/<metodo>``):

- ``fusioni_clustering.csv``: una riga per fusione con partizione e indicatori;
- ``errori.json``: chiavi escluse con il motivo;
- ``riepilogo.json``: parametri, conteggi, similarità tra le coppie, partizioni fino a K massimo, stato finale;
- ``grafici/indicatori_{distanze,varianza,bilanciamento}.png``;
- ``dendrogrammi/dendrogramma_{K}_cluster.png`` per K = 2..65 (default).

L'Excel delle partizioni si genera con ``analisi.semantica.clustering_gerarchico.excel_cluster``.
Le scelte sono descritte in docs/analisi_semantica/clustering_gerarchico/.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from analisi.comune.output import percorsi_relativi
from analisi.macro.clustering.gerarchico.calcolo import (
    aggiungi_nomi_alle_fusioni,
    ricostruisci_fusioni_cluster,
    storia_divisioni,
)
from analisi.macro.clustering.gerarchico.grafici import grafici_indicatori
from analisi.semantica.clustering_gerarchico.calcolo import (
    METODI_COSENO,
    calcola_linkage_coseno,
    indicatori_cluster,
    statistiche_similarita,
)
from analisi.semantica.clustering_gerarchico.caricamento import (
    DESCRIZIONE_MOTIVI,
    DatiEmbeddingChiavi,
    carica_embedding_chiavi,
)
from analisi.semantica.clustering_gerarchico.grafici import (
    GRUPPI_INDICATORI_COSENO,
    K_MASSIMO,
    crea_dendrogrammi_colorati,
)
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "semantica" / "clustering_gerarchico"
METODO_PREDEFINITO = "complete"


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_fusioni": cartella / "fusioni_clustering.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "dendrogrammi": cartella / "dendrogrammi",
        "grafici": {
            nome: cartella / "grafici" / f"indicatori_{nome}.png" for nome in GRUPPI_INDICATORI_COSENO
        },
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def riepilogo_partizioni(storia, dati: DatiEmbeddingChiavi) -> list[dict]:
    """Per ogni K: divisione, W, R² e, per cluster, numerosità, alimenti, similarità e rappresentante."""
    indice = {etichetta: i for i, etichetta in enumerate(dati.etichette)}
    alimenti = dict(zip(dati.etichette, dati.chiavi["numero_alimenti"]))
    nomi = dati.nomi_per_etichetta
    partizioni = []
    for voce in storia:
        cluster = []
        for numero, membri in enumerate(voce["composizione"], start=1):
            righe = [indice[e] for e in membri]
            indicatori = indicatori_cluster(dati.vettori[righe], [nomi[e] for e in membri])
            cluster.append({
                "cluster": numero,
                "numero_alimenti": int(sum(alimenti[e] for e in membri)),
                **indicatori,
            })
        partizioni.append({
            "k": voce["k"],
            "cluster_diviso": voce["cluster_diviso"],
            "distanza": voce["distanza"],
            "varianza_intracluster": voce["varianza_intracluster"],
            "r2": voce["r2"],
            "cluster": cluster,
        })
    return partizioni


def esegui_clustering(
    dati: DatiEmbeddingChiavi, cartella_output, *, metodo=METODO_PREDEFINITO, k_massimo=K_MASSIMO,
) -> dict:
    """Esegue il clustering sugli embedding già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``, che viene scritto
    anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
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
        "tipo_clustering": "gerarchico agglomerativo",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metodo_linkage": metodo,
        "metrica": "coseno (distanza = 1 − similarità coseno)",
        "oggetto": "chiavi degli alimenti (un embedding per chiave)",
        "modello_embedding": dati.modello,
        "digest_modello": dati.digest_modello,
        "dimensione_embedding": int(dati.vettori.shape[1]) if dati.vettori.size else None,
        "normalizzazione": "L2 (norma 1 per vettore)",
        "nota_varianze": (
            "W, B e T sono calcolate come nei macronutrienti sui vettori a norma 1 "
            "(distanza euclidea al centroide); le distanze di fusione sono distanze coseno"
        ),
        "k_massimo": k_massimo,
        "numero_chiavi_catalogo": dati.numero_chiavi_catalogo,
        "numero_chiavi_escluse": len(dati.escluse),
        "numero_chiavi_utilizzate": len(etichette),
        "numero_alimenti_coperti": int(dati.chiavi["numero_alimenti"].sum()),
        "esclusi_per_motivo": dict(Counter(v["motivo"] for v in dati.escluse)),
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(etichette) < 2:
        motivo = "Restano meno di due chiavi con embedding."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    if metodo not in METODI_COSENO:
        motivo = (
            f"metodo {metodo!r} non ammesso con la distanza coseno. Valori ammessi: "
            + ", ".join(sorted(METODI_COSENO))
        )
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    k_effettivo = min(k_massimo, len(etichette))
    if k_effettivo < 2:
        motivo = "k_massimo deve essere almeno 2."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        riepilogo["similarita_coppie"] = statistiche_similarita(dati.vettori)
        matrice_linkage = calcola_linkage_coseno(dati.vettori, metodo)
        fusioni = ricostruisci_fusioni_cluster(matrice_linkage, etichette, dati.vettori)
        fusioni = aggiungi_nomi_alle_fusioni(fusioni, dati.nomi_per_etichetta)
        percorsi["csv_fusioni"].parent.mkdir(parents=True, exist_ok=True)
        fusioni.to_csv(percorsi["csv_fusioni"], index=False, encoding="utf-8")

        riepilogo["varianza_totale"] = float(fusioni["varianza_totale"].iloc[0])
        riepilogo["scomposizione_varianza_verificata"] = True
        riepilogo["scarto_massimo_scomposizione_varianza"] = float(
            np.abs(
                fusioni["varianza_intracluster"] + fusioni["varianza_tra_cluster"]
                - fusioni["varianza_totale"]
            ).max()
        )
        riepilogo["numero_fusioni"] = len(fusioni)

        storia = storia_divisioni(matrice_linkage, etichette, dati.vettori, k_effettivo)
        riepilogo["partizioni"] = riepilogo_partizioni(storia, dati)

        grafici_indicatori(
            fusioni, percorsi["grafici"], gruppi=GRUPPI_INDICATORI_COSENO, k_massimo=k_effettivo,
        )
        dendrogrammi = crea_dendrogrammi_colorati(
            matrice_linkage, dati.chiavi["nome"].tolist(), percorsi["dendrogrammi"],
            titolo=f"Clustering gerarchico semantico delle chiavi ({metodo}, distanza coseno)",
            k_massimo=k_effettivo,
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    riepilogo["numero_dendrogrammi"] = len(dendrogrammi)
    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--metodo", default=METODO_PREDEFINITO,
        help="metodo di linkage: " + ", ".join(sorted(METODI_COSENO)) + " (default: complete)",
    )
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO,
                        help=f"modello degli embedding (default: {MODELLO_PREDEFINITO})")
    parser.add_argument("--k-max", type=int, default=K_MASSIMO,
                        help=f"numero massimo di cluster per dendrogrammi e partizioni (default: {K_MASSIMO})")
    parser.add_argument(
        "--cartella-output", type=Path, default=None,
        help="cartella dei risultati (default: data/analysis/semantica/clustering_gerarchico/<metodo>)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_BASE_OUTPUT / argomenti.metodo

    dati = carica_embedding_chiavi(modello=argomenti.modello)
    riepilogo = esegui_clustering(dati, cartella, metodo=argomenti.metodo, k_massimo=argomenti.k_max)
    print(
        f"Clustering completato: {riepilogo['numero_chiavi_utilizzate']} chiavi "
        f"({riepilogo['numero_alimenti_coperti']} alimenti), "
        f"{riepilogo['numero_chiavi_escluse']} escluse, {riepilogo['numero_dendrogrammi']} dendrogrammi. "
        f"Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
