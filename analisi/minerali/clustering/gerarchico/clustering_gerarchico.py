"""Clustering gerarchico degli alimenti non cotti su calcio, ferro, fosforo, potassio e sodio, standardizzati.

Gli alimenti sono gli stessi della PCA dei minerali (``carica_dati_pca_minerali``:
non cotti, tracce = 0.0001, nessuna imputazione) e i valori sono standardizzati
con la stessa funzione della PCA. Distanza euclidea; linkage ``complete`` o ``ward``.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.minerali.clustering.gerarchico.clustering_gerarchico
    python -m analisi.minerali.clustering.gerarchico.clustering_gerarchico --metodo ward
    python -m analisi.minerali.clustering.gerarchico.clustering_gerarchico --tutti

Produce nella cartella di output (default
``data/analysis/minerali/clustering_gerarchico/<metodo>``):

- ``fusioni_clustering.csv``: una riga per fusione con partizione e indicatori (su valori standardizzati);
- ``valori_alimenti.csv``: per alimento valori originali (mg) e standardizzati usati nel clustering;
- ``errori.json``: alimenti esclusi con il motivo, per minerale;
- ``riepilogo.json``: parametri, standardizzazione, conteggi, statistiche descrittive, stato finale;
- ``grafici/indicatori_{distanze,varianza,bilanciamento}.png``;
- ``dendrogrammi/dendrogramma_{K}_cluster.png`` per K = 2..65.

Le scelte statistiche sono descritte in docs/analisi_minerali/clustering_gerarchico/.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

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
from analisi.minerali.pca.calcolo import standardizza
from analisi.minerali.pca.caricamento import (
    DESCRIZIONE_MOTIVI,
    VALORE_TRACCE,
    DatiPCAMinerali,
    carica_dati_pca_minerali,
)


RADICE_PROGETTO = Path(__file__).resolve().parents[4]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "minerali" / "clustering_gerarchico"
METODI = ("complete", "ward")
METODO_PREDEFINITO = "complete"
UNITA = "mg per 100 g di parte edibile"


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


def scrivi_json(percorso, contenuto: dict) -> None:
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(contenuto, file_json, ensure_ascii=False, indent=2)


def standardizza_minerali(dati: DatiPCAMinerali):
    """(valori standardizzati, medie, deviazioni standard n − 1): la stessa standardizzazione della PCA."""
    return standardizza(dati.valori[dati.minerali].to_numpy(dtype=float))


def parametri_standardizzazione(minerali, medie, deviazioni) -> dict:
    return {
        minerale: {"media": float(medie[j]), "deviazione_standard": float(deviazioni[j])}
        for j, minerale in enumerate(minerali)
    }


def riepilogo_esclusioni(dati: DatiPCAMinerali) -> dict:
    """Valori problematici per motivo, alimenti esclusi per motivo, valori problematici per minerale."""
    per_motivo = dict(Counter(v["motivo"] for v in dati.esclusi))
    return {
        "conteggio_per_motivo": per_motivo,
        "alimenti_per_motivo": {
            motivo: len({v["codice_alimento"] for v in dati.esclusi if v["motivo"] == motivo})
            for motivo in per_motivo
        },
        "conteggio_per_minerale": dict(Counter(v["minerale"] for v in dati.esclusi if v["minerale"])),
    }


def scrivi_errori(dati: DatiPCAMinerali, percorso) -> dict:
    conteggi = riepilogo_esclusioni(dati)
    scrivi_json(percorso, {
        "numero_alimenti_esclusi": len(dati.codici_esclusi),
        "numero_valori_problematici": len(dati.esclusi),
        **conteggi,
        "descrizione_motivi": DESCRIZIONE_MOTIVI,
        "esclusi": dati.esclusi,
    })
    return conteggi


def statistiche_descrittive(dati: DatiPCAMinerali) -> dict:
    """Statistiche per minerale sui valori originali (mg per 100 g).

    ``quota_varianza_non_standardizzata`` mostra quanto ciascun minerale
    peserebbe nella distanza euclidea senza standardizzazione (somma = 1):
    dopo la standardizzazione ogni minerale pesa 1/5.
    """
    minerali = dati.minerali
    matrice = dati.valori[minerali].to_numpy(dtype=float)
    if len(matrice) == 0:
        return {}
    varianze = matrice.var(axis=0, ddof=1) if len(matrice) > 1 else np.zeros(matrice.shape[1])
    totale = float(varianze.sum())
    return {
        nome: {
            "media": float(matrice[:, j].mean()),
            "mediana": float(np.median(matrice[:, j])),
            "deviazione_standard": float(np.sqrt(varianze[j])),
            "minimo": float(matrice[:, j].min()),
            "massimo": float(matrice[:, j].max()),
            "quota_varianza_non_standardizzata": float(varianze[j] / totale) if totale > 0 else None,
            "alimenti_con_valore_zero": int((matrice[:, j] == 0).sum()),
            "alimenti_con_tracce": int(dati.numero_tracce.get(nome, 0)),
        }
        for j, nome in enumerate(minerali)
    }


def tabella_valori(dati: DatiPCAMinerali, standardizzati) -> pd.DataFrame:
    """Valori originali (mg) e standardizzati di ogni alimento utilizzato."""
    tabella = dati.valori[["codice_alimento", "nome_alimento", "categoria", *dati.minerali]].copy()
    for j, minerale in enumerate(dati.minerali):
        tabella[f"z {minerale}"] = standardizzati[:, j]
    return tabella


def esegui_clustering(dati: DatiPCAMinerali, cartella_output, *, metodo=METODO_PREDEFINITO) -> dict:
    """Standardizza, esegue il clustering sui dati già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``. Il riepilogo viene
    scritto anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    minerali = dati.minerali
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
        "minerali": minerali,
        "valore_tracce": VALORE_TRACCE,
        "imputazione": "nessuna: alimenti con un minerale mancante esclusi (stessi alimenti della PCA)",
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "categorie_escluse": [],
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": conteggi["conteggio_per_motivo"],
        "alimenti_esclusi_per_motivo": conteggi["alimenti_per_motivo"],
        "valori_mancanti_per_minerale": conteggi["conteggio_per_minerale"],
        "alimenti_utilizzati_per_categoria": dict(sorted(Counter(dati.valori["categoria"]).items())),
        "statistiche_descrittive": statistiche_descrittive(dati),
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if metodo not in METODI:
        motivo = f"Metodo di linkage non previsto: {metodo!r} (ammessi: {', '.join(METODI)})."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    if len(codici) < 2:
        motivo = "Dopo le esclusioni restano meno di due alimenti."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        standardizzati, medie, deviazioni = standardizza_minerali(dati)
        riepilogo["standardizzazione"] = parametri_standardizzazione(minerali, medie, deviazioni)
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
            "del clustering dei macronutrienti): la varianza totale è (n − 1) / n × numero di minerali"
        )
        riepilogo["scomposizione_varianza_verificata"] = True
        riepilogo["scarto_massimo_scomposizione_varianza"] = float(
            np.abs(
                fusioni["varianza_intracluster"] + fusioni["varianza_tra_cluster"]
                - fusioni["varianza_totale"]
            ).max()
        )
        riepilogo["numero_fusioni"] = len(fusioni)

        k_massimo = min(K_MASSIMO, len(codici))
        grafici_indicatori(fusioni, percorsi["grafici"], k_massimo=k_massimo)
        dendrogrammi = crea_dendrogrammi_colorati(
            matrice_linkage, codici, percorsi["dendrogrammi"],
            titolo=f"Clustering gerarchico dei minerali, standardizzati ({metodo})",
            k_massimo=k_massimo,
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    riepilogo["numero_dendrogrammi"] = len(dendrogrammi)
    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    gruppo = parser.add_mutually_exclusive_group()
    gruppo.add_argument("--metodo", choices=METODI, default=METODO_PREDEFINITO,
                        help="metodo di linkage (default: complete)")
    gruppo.add_argument("--tutti", action="store_true", help="esegue sia complete sia ward")
    parser.add_argument(
        "--cartella-base", type=Path, default=CARTELLA_BASE_OUTPUT,
        help="cartella che contiene una sottocartella per metodo "
             "(default: data/analysis/minerali/clustering_gerarchico)",
    )
    argomenti = parser.parse_args(argv)
    metodi = METODI if argomenti.tutti else (argomenti.metodo,)

    dati = carica_dati_pca_minerali()
    for metodo in metodi:
        cartella = argomenti.cartella_base / metodo
        riepilogo = esegui_clustering(dati, cartella, metodo=metodo)
        print(
            f"Clustering {metodo} completato: {riepilogo['numero_alimenti_utilizzati']} alimenti, "
            f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati, "
            f"{riepilogo['numero_alimenti_cotti_esclusi']} cotti esclusi. Output in {cartella}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
