"""PCA standardizzata degli alimenti non cotti su nove variabili di aminoacidi essenziali.

Variabili: Istidina, Isoleucina, Leucina, Lisina, Treonina, Triptofano, Valina,
Metionina + Cistina, Fenilalanina + Tirosina (g per 100 g di proteine).

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.aminoacidi.pca.pca
    python -m analisi.aminoacidi.pca.pca --cartella-output <dir>

Produce nella cartella di output (default ``data/analysis/aminoacidi/pca``):

- ``punteggi.csv``: per alimento categoria, valori originali, valori standardizzati, punteggi;
- ``componenti.csv``: per componente varianza spiegata, loadings e correlazioni con le variabili;
- ``errori.json``: alimenti esclusi con il motivo, per aminoacido;
- ``riepilogo.json``: parametri, standardizzazione, conteggi, correlazioni, risultati, stato finale;
- ``grafici/biplot_pc1_pc2.png`` e ``grafici/varianza_spiegata.png``;
- ``grafici/biplot_3d_pc1_pc2_pc3.html``: biplot 3D interattivo.

Le scelte statistiche sono descritte in docs/analisi_aminoacidi/pca/.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

from analisi.aminoacidi.caricamento import (
    UNITA,
    VALORE_TRACCE,
    DatiAminoacidi,
    carica_aminoacidi,
)
from analisi.aminoacidi.comune import descrizione_solo_tracce, scrivi_errori, scrivi_json
from analisi.aminoacidi.pca.grafici import (
    biplot_3d_aminoacidi,
    biplot_aminoacidi,
    grafico_varianza_aminoacidi,
)
from analisi.minerali.pca.calcolo import (
    QUOTA_FRECCE,
    QUOTA_VICINANZA,
    esegui_pca_standardizzata,
    fattore_scala_frecce,
    gruppi_estremi,
)


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_OUTPUT_PREDEFINITA = RADICE_PROGETTO / "data" / "analysis" / "aminoacidi" / "pca"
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


def statistiche_descrittive(valori: pd.DataFrame, variabili) -> dict:
    """Statistiche per variabile sui valori originali (g per 100 g di proteine).

    ``quota_varianza_non_standardizzata`` mostra quanto ciascuna variabile
    peserebbe in una PCA senza standardizzazione (somma delle quote = 1).
    """
    matrice = valori[list(variabili)].to_numpy(dtype=float)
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
        }
        for j, nome in enumerate(variabili)
    }


def _nomi_componenti(numero) -> list[str]:
    return [f"PC{k}" for k in range(1, numero + 1)]


def tabella_punteggi(valori: pd.DataFrame, variabili, risultato) -> pd.DataFrame:
    tabella = valori[["codice_alimento", "nome_alimento", "categoria", *variabili]].copy()
    originali = valori[list(variabili)].to_numpy(dtype=float)
    standardizzati = (originali - risultato.medie) / risultato.deviazioni_standard
    for j, variabile in enumerate(variabili):
        tabella[f"z {variabile}"] = standardizzati[:, j]
    punteggi = risultato.pca.punteggi
    for j, nome in enumerate(_nomi_componenti(punteggi.shape[1])):
        tabella[nome] = punteggi[:, j]
    return tabella


def tabella_componenti(risultato, variabili) -> pd.DataFrame:
    pca = risultato.pca
    tabella = pd.DataFrame({
        "componente": _nomi_componenti(len(pca.varianza_spiegata)),
        "varianza_spiegata": pca.varianza_spiegata,
        "percentuale_varianza_spiegata": pca.rapporto_varianza_spiegata * 100,
        "percentuale_varianza_cumulata": pca.rapporto_cumulato * 100,
    })
    for j, variabile in enumerate(variabili):
        tabella[f"loading {variabile}"] = pca.componenti[:, j]
    correlazioni = risultato.correlazioni_variabili_componenti()
    for j, variabile in enumerate(variabili):
        tabella[f"correlazione {variabile}"] = correlazioni[:, j]
    return tabella


def esegui_analisi_pca(dati: DatiAminoacidi, cartella_output) -> dict:
    """Standardizza, esegue la PCA sui dati già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``. Il riepilogo viene
    scritto anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    variabili = dati.variabili
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    conteggi = scrivi_errori(dati, percorsi["json_errori"])

    riepilogo = {
        "tipo_analisi": "analisi delle componenti principali (PCA) su dati standardizzati",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "implementazione": f"sklearn.decomposition.PCA (scikit-learn {sklearn.__version__}), svd_solver='full'",
        "standardizzato": True,
        "centrato": True,
        "metodo_standardizzazione": "(x − media) / deviazione standard con denominatore n − 1",
        "unita": f"{UNITA} (prima della standardizzazione)",
        "variabili": variabili,
        "valore_tracce": VALORE_TRACCE,
        "imputazione": "nessuna: alimenti con una componente mancante esclusi",
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": conteggi["conteggio_per_motivo"],
        "alimenti_esclusi_per_motivo": conteggi["alimenti_per_motivo"],
        "valori_mancanti_per_aminoacido": conteggi["conteggio_per_aminoacido"],
        "alimenti_con_tracce_per_aminoacido": dati.numero_tracce,
        "alimenti_solo_tracce": descrizione_solo_tracce(dati),
        "alimenti_utilizzati_per_categoria": dict(sorted(Counter(dati.valori["categoria"]).items())),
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
        valori = dati.valori
        if valori[variabili].isna().any().any():
            raise ValueError("Valori mancanti nella matrice degli aminoacidi.")
        riepilogo["statistiche_descrittive"] = statistiche_descrittive(valori, variabili)
        originali = valori[variabili].to_numpy(dtype=float)
        risultato = esegui_pca_standardizzata(originali)
        pca = risultato.pca
        riepilogo["standardizzazione"] = {
            variabile: {
                "media": float(risultato.medie[j]),
                "deviazione_standard": float(risultato.deviazioni_standard[j]),
            }
            for j, variabile in enumerate(variabili)
        }
        correlazioni = np.corrcoef(originali, rowvar=False)
        riepilogo["matrice_correlazione"] = {
            a: {b: float(correlazioni[i, j]) for j, b in enumerate(variabili)}
            for i, a in enumerate(variabili)
        }

        fattore = fattore_scala_frecce(pca.punteggi, pca.componenti)
        estremi = gruppi_estremi(pca.punteggi, NUMERO_ETICHETTE_BIPLOT)

        punteggi = tabella_punteggi(valori, variabili, risultato)
        componenti = tabella_componenti(risultato, variabili)
        percorsi["csv_punteggi"].parent.mkdir(parents=True, exist_ok=True)
        punteggi.to_csv(percorsi["csv_punteggi"], index=False, encoding="utf-8")
        componenti.to_csv(percorsi["csv_componenti"], index=False, encoding="utf-8")

        correlazioni_pc = risultato.correlazioni_variabili_componenti()
        nomi_pc = _nomi_componenti(len(pca.varianza_spiegata))
        riepilogo["risultati"] = {
            "varianza_totale": pca.varianza_totale,
            "nota_varianza": (
                "dati standardizzati: la varianza totale è il numero di variabili e la varianza "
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
                    "loadings": {v: float(pca.componenti[k, j]) for j, v in enumerate(variabili)},
                    "correlazioni_variabili": {
                        v: float(correlazioni_pc[k, j]) for j, v in enumerate(variabili)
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

        _, etichettati = biplot_aminoacidi(
            pca.punteggi, pca.componenti, pca.rapporto_varianza_spiegata, variabili,
            valori["categoria"].tolist(), valori["nome_alimento"].tolist(),
            percorsi["grafici"]["biplot"], fattore_frecce=fattore, gruppi_etichette=estremi,
        )
        riepilogo["biplot"]["gruppi_etichettati"] = [
            {"etichettato": etichettato, "alimenti": alimenti}
            for etichettato, alimenti in zip(etichettati, gruppi)
        ]
        grafico_varianza_aminoacidi(pca.rapporto_varianza_spiegata, percorsi["grafici"]["varianza"])

        if pca.punteggi.shape[1] >= 3:
            fattore_3d = fattore_scala_frecce(pca.punteggi, pca.componenti, assi=(0, 1, 2))
            biplot_3d_aminoacidi(
                pca.punteggi, pca.componenti, pca.rapporto_varianza_spiegata, variabili,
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
        help="cartella dei risultati (default: data/analysis/aminoacidi/pca)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_OUTPUT_PREDEFINITA

    dati = carica_aminoacidi()
    riepilogo = esegui_analisi_pca(dati, cartella)
    componenti = riepilogo["risultati"]["componenti"]
    print(
        f"PCA completata: {riepilogo['numero_alimenti_utilizzati']} alimenti "
        f"({riepilogo['alimenti_solo_tracce']['numero']} con sole tracce), "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati. "
        f"PC1 {componenti['PC1']['percentuale_varianza_spiegata']:.1f} %, "
        f"PC1+PC2 {componenti['PC2']['percentuale_varianza_cumulata']:.1f} %. "
        f"Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
