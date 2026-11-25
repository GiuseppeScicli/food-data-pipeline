"""PCA standardizzata degli alimenti non cotti su calcio, ferro, fosforo, potassio e sodio.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.minerali.pca.pca
    python -m analisi.minerali.pca.pca --cartella-output <dir>

Produce nella cartella di output (default ``data/analysis/minerali/pca``):

- ``punteggi.csv``: per alimento categoria, valori originali in mg, valori standardizzati, punteggi;
- ``componenti.csv``: per componente varianza spiegata, loadings e correlazioni con i minerali;
- ``errori.json``: alimenti esclusi con il motivo, per minerale;
- ``riepilogo.json``: parametri, standardizzazione, conteggi, correlazioni, risultati, stato finale;
- ``grafici/biplot_pc1_pc2.png`` e ``grafici/varianza_spiegata.png``;
- ``grafici/biplot_3d_pc1_pc2_pc3.html``: biplot 3D interattivo.

Le scelte statistiche sono descritte in docs/analisi_minerali/pca/.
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
import sklearn

from analisi.minerali.pca.calcolo import (
    QUOTA_FRECCE,
    QUOTA_VICINANZA,
    esegui_pca_standardizzata,
    fattore_scala_frecce,
    gruppi_estremi,
)
from analisi.minerali.pca.caricamento import (
    DESCRIZIONE_MOTIVI,
    VALORE_TRACCE,
    DatiPCAMinerali,
    carica_dati_pca_minerali,
)
from analisi.minerali.pca.grafici import (
    biplot_3d_minerali,
    biplot_minerali,
    grafico_varianza_minerali,
)


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_OUTPUT_PREDEFINITA = RADICE_PROGETTO / "data" / "analysis" / "minerali" / "pca"
NUMERO_ETICHETTE_BIPLOT = 10


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_punteggi": cartella / "punteggi.csv",
        "csv_componenti": cartella / "componenti.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "grafici": {
            "biplot": cartella / "grafici" / "biplot_pc1_pc2.png",
            "varianza": cartella / "grafici" / "varianza_spiegata.png",
            "biplot_3d": cartella / "grafici" / "biplot_3d_pc1_pc2_pc3.html",
        },
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(contenuto, file_json, ensure_ascii=False, indent=2)


def statistiche_descrittive(valori: pd.DataFrame, minerali, numero_tracce) -> dict:
    """Statistiche per minerale sui valori originali (mg per 100 g).

    ``quota_varianza_non_standardizzata`` mostra quanto ciascun minerale
    peserebbe in una PCA senza standardizzazione (somma delle quote = 1): è il
    motivo per cui i dati sono standardizzati.
    """
    matrice = valori[list(minerali)].to_numpy(dtype=float)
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
            "alimenti_con_tracce": int(numero_tracce.get(nome, 0)),
        }
        for j, nome in enumerate(minerali)
    }


def _nomi_componenti(numero) -> list[str]:
    return [f"PC{k}" for k in range(1, numero + 1)]


def tabella_punteggi(valori: pd.DataFrame, minerali, risultato) -> pd.DataFrame:
    tabella = valori[["codice_alimento", "nome_alimento", "categoria", *minerali]].copy()
    originali = valori[list(minerali)].to_numpy(dtype=float)
    standardizzati = (originali - risultato.medie) / risultato.deviazioni_standard
    for j, minerale in enumerate(minerali):
        tabella[f"z {minerale}"] = standardizzati[:, j]
    punteggi = risultato.pca.punteggi
    for j, nome in enumerate(_nomi_componenti(punteggi.shape[1])):
        tabella[nome] = punteggi[:, j]
    return tabella


def tabella_componenti(risultato, minerali) -> pd.DataFrame:
    pca = risultato.pca
    tabella = pd.DataFrame({
        "componente": _nomi_componenti(len(pca.varianza_spiegata)),
        "varianza_spiegata": pca.varianza_spiegata,
        "percentuale_varianza_spiegata": pca.rapporto_varianza_spiegata * 100,
        "percentuale_varianza_cumulata": pca.rapporto_cumulato * 100,
    })
    for j, minerale in enumerate(minerali):
        tabella[f"loading {minerale}"] = pca.componenti[:, j]
    correlazioni = risultato.correlazioni_variabili_componenti()
    for j, minerale in enumerate(minerali):
        tabella[f"correlazione {minerale}"] = correlazioni[:, j]
    return tabella


def esegui_analisi_pca(dati: DatiPCAMinerali, cartella_output) -> dict:
    """Standardizza, esegue la PCA sui dati già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``. Il riepilogo viene
    scritto anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    minerali = dati.minerali
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    per_motivo = dict(Counter(v["motivo"] for v in dati.esclusi))
    alimenti_per_motivo = {
        motivo: len({v["codice_alimento"] for v in dati.esclusi if v["motivo"] == motivo})
        for motivo in per_motivo
    }
    esclusi_per_minerale = dict(Counter(v["minerale"] for v in dati.esclusi if v["minerale"]))

    _scrivi_json(
        percorsi["json_errori"],
        {
            "numero_alimenti_esclusi": len(dati.codici_esclusi),
            "numero_valori_problematici": len(dati.esclusi),
            "conteggio_per_motivo": per_motivo,
            "alimenti_per_motivo": alimenti_per_motivo,
            "conteggio_per_minerale": esclusi_per_minerale,
            "descrizione_motivi": DESCRIZIONE_MOTIVI,
            "esclusi": dati.esclusi,
        },
    )

    riepilogo = {
        "tipo_analisi": "analisi delle componenti principali (PCA) su dati standardizzati",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "implementazione": f"sklearn.decomposition.PCA (scikit-learn {sklearn.__version__}), svd_solver='full'",
        "standardizzato": True,
        "centrato": True,
        "metodo_standardizzazione": "(x − media) / deviazione standard con denominatore n − 1",
        "unita": "mg per 100 g di parte edibile (prima della standardizzazione)",
        "minerali": minerali,
        "valore_tracce": VALORE_TRACCE,
        "imputazione": "nessuna: alimenti con un minerale mancante esclusi",
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": per_motivo,
        "alimenti_esclusi_per_motivo": alimenti_per_motivo,
        "valori_mancanti_per_minerale": esclusi_per_minerale,
        "alimenti_utilizzati_per_categoria": dict(sorted(Counter(dati.valori["categoria"]).items())),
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
        valori = dati.valori
        if valori[minerali].isna().any().any():
            raise ValueError("Valori mancanti nella matrice dei minerali.")
        riepilogo["statistiche_descrittive"] = statistiche_descrittive(
            valori, minerali, dati.numero_tracce
        )
        originali = valori[minerali].to_numpy(dtype=float)
        risultato = esegui_pca_standardizzata(originali)
        pca = risultato.pca
        riepilogo["standardizzazione"] = {
            minerale: {
                "media": float(risultato.medie[j]),
                "deviazione_standard": float(risultato.deviazioni_standard[j]),
            }
            for j, minerale in enumerate(minerali)
        }
        correlazioni = np.corrcoef(originali, rowvar=False)
        riepilogo["matrice_correlazione"] = {
            a: {b: float(correlazioni[i, j]) for j, b in enumerate(minerali)}
            for i, a in enumerate(minerali)
        }

        fattore = fattore_scala_frecce(pca.punteggi, pca.componenti)
        estremi = gruppi_estremi(pca.punteggi, NUMERO_ETICHETTE_BIPLOT)

        punteggi = tabella_punteggi(valori, minerali, risultato)
        componenti = tabella_componenti(risultato, minerali)
        percorsi["csv_punteggi"].parent.mkdir(parents=True, exist_ok=True)
        punteggi.to_csv(percorsi["csv_punteggi"], index=False, encoding="utf-8")
        componenti.to_csv(percorsi["csv_componenti"], index=False, encoding="utf-8")

        correlazioni_pc = risultato.correlazioni_variabili_componenti()
        nomi_pc = _nomi_componenti(len(pca.varianza_spiegata))
        riepilogo["risultati"] = {
            "varianza_totale": pca.varianza_totale,
            "nota_varianza": (
                "dati standardizzati: la varianza totale è il numero di minerali e la varianza "
                "spiegata di una componente è il suo autovalore della matrice di correlazione "
                "(criterio di Kaiser: autovalore > 1)"
            ),
            "scomposizione_varianza_verificata": True,
            "scarto_scomposizione_varianza": pca.scarto_scomposizione_varianza,
            "componenti": {
                nome: {
                    "varianza_spiegata": float(pca.varianza_spiegata[k]),
                    "percentuale_varianza_spiegata": float(pca.rapporto_varianza_spiegata[k] * 100),
                    "percentuale_varianza_cumulata": float(pca.rapporto_cumulato[k] * 100),
                    "loadings": {m: float(pca.componenti[k, j]) for j, m in enumerate(minerali)},
                    "correlazioni_minerali": {
                        m: float(correlazioni_pc[k, j]) for j, m in enumerate(minerali)
                    },
                }
                for k, nome in enumerate(nomi_pc)
            },
        }
        riepilogo["biplot"] = {
            "componenti": ["PC1", "PC2"],
            "fattore_scala_frecce": fattore,
            "regola_fattore": (
                f"la freccia più lunga è il {QUOTA_FRECCE:.0%} della distanza dall'origine "
                "dell'alimento più lontano"
            ),
            "regola_etichette": (
                f"i {NUMERO_ETICHETTE_BIPLOT} gruppi più lontani dall'origine nel piano PC1–PC2; "
                f"un alimento entra nel gruppo se dista dal capofila al più il {QUOTA_VICINANZA:.0%} "
                "della distanza massima dall'origine; un'etichetta senza spazio libero è omessa "
                "(etichettato = false)"
            ),
        }
        gruppi = [
            [
                {
                    "codice_alimento": codici[i],
                    "nome_alimento": str(valori["nome_alimento"].iloc[i]),
                    "PC1": float(pca.punteggi[i, 0]),
                    "PC2": float(pca.punteggi[i, 1]),
                }
                for i in gruppo
            ]
            for gruppo in estremi
        ]

        _, etichettati = biplot_minerali(
            pca.punteggi, pca.componenti, pca.rapporto_varianza_spiegata, minerali,
            valori["categoria"].tolist(), valori["nome_alimento"].tolist(),
            percorsi["grafici"]["biplot"], fattore_frecce=fattore, gruppi_etichette=estremi,
        )
        riepilogo["biplot"]["gruppi_etichettati"] = [
            {"etichettato": etichettato, "alimenti": alimenti}
            for etichettato, alimenti in zip(etichettati, gruppi)
        ]
        grafico_varianza_minerali(pca.rapporto_varianza_spiegata, percorsi["grafici"]["varianza"])

        if pca.punteggi.shape[1] >= 3:
            fattore_3d = fattore_scala_frecce(pca.punteggi, pca.componenti, assi=(0, 1, 2))
            biplot_3d_minerali(
                pca.punteggi, pca.componenti, pca.rapporto_varianza_spiegata, minerali,
                valori["categoria"].tolist(), valori["nome_alimento"].tolist(), originali,
                percorsi["grafici"]["biplot_3d"], fattore_frecce=fattore_3d,
            )
            riepilogo["biplot_3d"] = {
                "creato": True,
                "componenti": ["PC1", "PC2", "PC3"],
                "fattore_scala_frecce": fattore_3d,
                "regola_fattore": (
                    f"la freccia più lunga è il {QUOTA_FRECCE:.0%} della distanza dall'origine "
                    "dell'alimento più lontano, nello spazio PC1–PC2–PC3"
                ),
                "percorso": str(percorsi["grafici"]["biplot_3d"]),
            }
        else:
            riepilogo["biplot_3d"] = {"creato": False, "motivo": "meno di tre componenti principali"}
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cartella-output", type=Path, default=None,
        help="cartella dei risultati (default: data/analysis/minerali/pca)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_OUTPUT_PREDEFINITA

    dati = carica_dati_pca_minerali()
    riepilogo = esegui_analisi_pca(dati, cartella)
    componenti = riepilogo["risultati"]["componenti"]
    print(
        f"PCA completata: {riepilogo['numero_alimenti_utilizzati']} alimenti, "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati. "
        f"PC1 {componenti['PC1']['percentuale_varianza_spiegata']:.1f} %, "
        f"PC1+PC2 {componenti['PC2']['percentuale_varianza_cumulata']:.1f} %. "
        f"Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
