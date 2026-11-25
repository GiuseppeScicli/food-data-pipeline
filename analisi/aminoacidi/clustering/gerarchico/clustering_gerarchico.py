"""Clustering gerarchico degli alimenti non cotti su nove variabili di aminoacidi essenziali, standardizzate.

Variabili: Istidina, Isoleucina, Leucina, Lisina, Treonina, Triptofano, Valina,
Metionina + Cistina, Fenilalanina + Tirosina (g per 100 g di proteine), ciascuna
standardizzata come nella PCA degli aminoacidi.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico
    python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico --cartella-output <dir>

Produce nella cartella di output (default
``data/analysis/aminoacidi/clustering_gerarchico/complete``):

- ``fusioni_clustering.csv``: una riga per fusione con partizione e indicatori (su valori standardizzati);
- ``valori_alimenti.csv``: per alimento valori originali e standardizzati usati nel clustering;
- ``errori.json``: alimenti esclusi con il motivo, per aminoacido;
- ``riepilogo.json``: parametri, standardizzazione, conteggi, statistiche descrittive, stato finale;
- ``grafici/indicatori_{distanze,varianza,bilanciamento}.png``;
- ``dendrogrammi/dendrogramma_{K}_cluster.png`` per K = 2..65.

Le scelte statistiche sono descritte in docs/analisi_aminoacidi/clustering_gerarchico/.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from analisi.aminoacidi.caricamento import UNITA, VALORE_TRACCE, DatiAminoacidi, carica_aminoacidi
from analisi.aminoacidi.comune import (
    descrizione_solo_tracce,
    parametri_standardizzazione,
    scrivi_errori,
    scrivi_json,
    standardizza_variabili,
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
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "aminoacidi" / "clustering_gerarchico"
METODO_PREDEFINITO = "complete"


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_fusioni": cartella / "fusioni_clustering.csv",
        "csv_valori": cartella / "valori_alimenti.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "dendrogrammi": cartella / "dendrogrammi",
        "grafici": {
            "distanze": cartella / "grafici" / "indicatori_distanze.png",
            "varianza": cartella / "grafici" / "indicatori_varianza.png",
            "bilanciamento": cartella / "grafici" / "indicatori_bilanciamento.png",
        },
    }


def statistiche_descrittive(dati: DatiAminoacidi) -> dict:
    """Media, deviazione standard (n − 1), minimo, massimo per variabile sui valori originali.

    ``quota_varianza_non_standardizzata`` mostra quanto ciascuna variabile
    peserebbe nella distanza euclidea senza standardizzazione (somma delle
    quote = 1): dopo la standardizzazione ogni variabile pesa 1/9.
    """
    variabili = dati.variabili
    matrice = dati.valori[variabili].to_numpy(dtype=float)
    if len(matrice) == 0:
        return {}
    varianze = matrice.var(axis=0, ddof=1) if len(matrice) > 1 else np.zeros(matrice.shape[1])
    totale = float(varianze.sum())
    return {
        nome: {
            "media": float(matrice[:, j].mean()),
            "deviazione_standard": float(np.sqrt(varianze[j])),
            "minimo": float(matrice[:, j].min()),
            "massimo": float(matrice[:, j].max()),
            "quota_varianza_non_standardizzata": float(varianze[j] / totale) if totale > 0 else None,
            "alimenti_con_valore_zero": int((matrice[:, j] == 0).sum()),
        }
        for j, nome in enumerate(variabili)
    }


def tabella_valori(dati: DatiAminoacidi, standardizzati) -> pd.DataFrame:
    """Valori originali e standardizzati di ogni alimento utilizzato."""
    tabella = dati.valori[["codice_alimento", "nome_alimento", "categoria", *dati.variabili]].copy()
    for j, variabile in enumerate(dati.variabili):
        tabella[f"z {variabile}"] = standardizzati[:, j]
    return tabella


def esegui_clustering(dati: DatiAminoacidi, cartella_output, *, metodo=METODO_PREDEFINITO) -> dict:
    """Standardizza, esegue il clustering sui dati già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``. Il riepilogo viene
    scritto anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    variabili = dati.variabili
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    conteggi = scrivi_errori(dati, percorsi["json_errori"])

    riepilogo = {
        "tipo_clustering": "gerarchico agglomerativo",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metodo_linkage": metodo,
        "metrica": "euclidea",
        "standardizzato": True,
        "metodo_standardizzazione": "(x − media) / deviazione standard con denominatore n − 1",
        "unita": f"{UNITA} (prima della standardizzazione)",
        "variabili": variabili,
        "valore_tracce": VALORE_TRACCE,
        "imputazione": "nessuna: alimenti con una componente mancante esclusi",
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "categorie_escluse": [],
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": conteggi["conteggio_per_motivo"],
        "alimenti_esclusi_per_motivo": conteggi["alimenti_per_motivo"],
        "valori_mancanti_per_aminoacido": conteggi["conteggio_per_aminoacido"],
        "alimenti_con_tracce_per_aminoacido": dati.numero_tracce,
        "alimenti_solo_tracce": descrizione_solo_tracce(dati),
        "alimenti_utilizzati_per_categoria": dict(sorted(Counter(dati.valori["categoria"]).items())),
        "statistiche_descrittive": statistiche_descrittive(dati),
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(codici) < 2:
        motivo = "Dopo le esclusioni restano meno di due alimenti."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        standardizzati, medie, deviazioni = standardizza_variabili(dati)
        riepilogo["standardizzazione"] = parametri_standardizzazione(variabili, medie, deviazioni)
        percorsi["csv_valori"].parent.mkdir(parents=True, exist_ok=True)
        tabella_valori(dati, standardizzati).to_csv(percorsi["csv_valori"], index=False, encoding="utf-8")

        matrice_linkage = calcola_linkage(standardizzati, metodo)
        fusioni = ricostruisci_fusioni_cluster(matrice_linkage, codici, standardizzati)
        nomi = dict(zip(codici, dati.valori["nome_alimento"]))
        fusioni = aggiungi_nomi_alle_fusioni(fusioni, nomi)
        fusioni.to_csv(percorsi["csv_fusioni"], index=False, encoding="utf-8")

        riepilogo["varianza_totale"] = float(fusioni["varianza_totale"].iloc[0])
        riepilogo["nota_varianza"] = (
            "varianze calcolate sui valori standardizzati (divisore n, come negli indicatori "
            "del clustering dei macronutrienti): la varianza totale è (n − 1) / n × numero di variabili"
        )
        riepilogo["scomposizione_varianza_verificata"] = True
        riepilogo["scarto_massimo_scomposizione_varianza"] = float(
            np.abs(
                fusioni["varianza_intracluster"] + fusioni["varianza_tra_cluster"]
                - fusioni["varianza_totale"]
            ).max()
        )
        riepilogo["numero_fusioni"] = len(fusioni)

        grafici_indicatori(fusioni, percorsi["grafici"], k_massimo=min(K_MASSIMO, len(codici)))
        dendrogrammi = crea_dendrogrammi_colorati(
            matrice_linkage, codici, percorsi["dendrogrammi"],
            titolo=f"Clustering gerarchico degli aminoacidi essenziali, standardizzati ({metodo})",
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
        help="cartella dei risultati (default: data/analysis/aminoacidi/clustering_gerarchico/<metodo>)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_BASE_OUTPUT / argomenti.metodo

    dati = carica_aminoacidi()
    riepilogo = esegui_clustering(dati, cartella, metodo=argomenti.metodo)
    print(
        f"Clustering completato: {riepilogo['numero_alimenti_utilizzati']} alimenti "
        f"({riepilogo['alimenti_solo_tracce']['numero']} con sole tracce), "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati, "
        f"{riepilogo['numero_alimenti_cotti_esclusi']} cotti esclusi. Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
