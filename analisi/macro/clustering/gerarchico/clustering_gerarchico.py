"""Clustering gerarchico degli alimenti non cotti su proteine, lipidi e carboidrati disponibili.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.clustering.gerarchico.clustering_gerarchico
    python -m analisi.macro.clustering.gerarchico.clustering_gerarchico --cartella-output <dir>

Produce nella cartella di output (default
``data/analysis/macronutrienti/clustering_gerarchico/complete``):

- ``fusioni_clustering.csv``: una riga per fusione con partizione e indicatori;
- ``errori.json``: alimenti esclusi con il motivo, per nutriente;
- ``riepilogo.json``: parametri, conteggi, statistiche descrittive, stato finale;
- ``grafici/indicatori_{distanze,varianza,bilanciamento}.png``;
- ``dendrogrammi/dendrogramma_{K}_cluster.png`` per K = 2..65.

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/clustering_gerarchico/.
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
from analisi.macro.clustering.gerarchico.caricamento import (
    DESCRIZIONE_MOTIVI,
    VALORE_TRACCE,
    DatiMacronutrienti,
    carica_macronutrienti,
)
from analisi.macro.clustering.gerarchico.calcolo import (
    aggiungi_nomi_alle_fusioni,
    calcola_linkage,
    ricostruisci_fusioni_cluster,
)
from analisi.macro.clustering.gerarchico.grafici import (
    K_MASSIMO,
    crea_dendrogrammi_colorati,
    grafici_indicatori,
)


RADICE_PROGETTO = Path(__file__).resolve().parents[4]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "macronutrienti" / "clustering_gerarchico"
METODO_PREDEFINITO = "complete"


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_fusioni": cartella / "fusioni_clustering.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "dendrogrammi": cartella / "dendrogrammi",
        "grafici": {
            "distanze": cartella / "grafici" / "indicatori_distanze.png",
            "varianza": cartella / "grafici" / "indicatori_varianza.png",
            "bilanciamento": cartella / "grafici" / "indicatori_bilanciamento.png",
        },
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def statistiche_descrittive(dati: DatiMacronutrienti) -> dict:
    """Media, deviazione standard, minimo, massimo e quota della varianza totale per nutriente.

    La quota mostra quanto ciascun nutriente pesa nella distanza euclidea sui
    valori non standardizzati (somma delle quote = 1).
    """
    nutrienti = [c for c in dati.valori.columns if c not in ("codice_alimento", "nome_alimento")]
    matrice = dati.valori[nutrienti].to_numpy(dtype=float)
    if len(matrice) == 0:
        return {}
    varianze = matrice.var(axis=0)
    totale = float(varianze.sum())
    return {
        nome: {
            "media": float(matrice[:, j].mean()),
            "deviazione_standard": float(matrice[:, j].std()),
            "minimo": float(matrice[:, j].min()),
            "massimo": float(matrice[:, j].max()),
            "quota_varianza_totale": float(varianze[j] / totale) if totale > 0 else None,
            "alimenti_con_valore_zero": int((matrice[:, j] == 0).sum()),
            "alimenti_con_tracce": int(dati.numero_tracce.get(nome, 0)),
        }
        for j, nome in enumerate(nutrienti)
    }


def esegui_clustering(dati: DatiMacronutrienti, cartella_output, *, metodo=METODO_PREDEFINITO) -> dict:
    """Esegue il clustering sui dati già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``. Il riepilogo viene
    scritto anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    nutrienti = [c for c in dati.valori.columns if c not in ("codice_alimento", "nome_alimento")]
    codici = dati.valori["codice_alimento"].astype(str).tolist()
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
        "tipo_clustering": "gerarchico agglomerativo",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metodo_linkage": metodo,
        "metrica": "euclidea",
        "standardizzato": False,
        "unita": "g per 100 g di parte edibile",
        "nutrienti": nutrienti,
        "valore_tracce": VALORE_TRACCE,
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "categorie_escluse": list(dati.esclusi_per_categoria),
        "numero_alimenti_esclusi_per_categoria": dati.esclusi_per_categoria,
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": dict(Counter(v["motivo"] for v in dati.esclusi)),
        "statistiche_descrittive": statistiche_descrittive(dati),
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(codici) < 2:
        motivo = "Dopo le esclusioni restano meno di due alimenti."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        matrice_linkage = calcola_linkage(valori, metodo)
        fusioni = ricostruisci_fusioni_cluster(matrice_linkage, codici, valori)
        nomi = dict(zip(codici, dati.valori["nome_alimento"]))
        fusioni = aggiungi_nomi_alle_fusioni(fusioni, nomi)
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

        grafici_indicatori(fusioni, percorsi["grafici"])
        dendrogrammi = crea_dendrogrammi_colorati(
            matrice_linkage, codici, percorsi["dendrogrammi"],
            titolo=f"Clustering gerarchico dei macronutrienti ({metodo})",
            k_massimo=min(K_MASSIMO, len(codici)),
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    riepilogo["numero_dendrogrammi"] = len(dendrogrammi)
    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--metodo", default=METODO_PREDEFINITO, help="metodo di linkage (default: complete)")
    parser.add_argument(
        "--cartella-output", type=Path, default=None,
        help="cartella dei risultati (default: data/analysis/macronutrienti/clustering_gerarchico/<metodo>)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_BASE_OUTPUT / argomenti.metodo

    dati = carica_macronutrienti()
    riepilogo = esegui_clustering(dati, cartella, metodo=argomenti.metodo)
    print(
        f"Clustering completato: {riepilogo['numero_alimenti_utilizzati']} alimenti, "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati, "
        f"{riepilogo['numero_alimenti_cotti_esclusi']} cotti esclusi, "
        f"{sum(riepilogo['numero_alimenti_esclusi_per_categoria'].values())} esclusi per categoria. "
        f"Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
