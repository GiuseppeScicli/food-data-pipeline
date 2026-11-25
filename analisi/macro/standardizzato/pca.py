"""PCA standardizzata dei macronutrienti: proteine, lipidi e carboidrati disponibili.

Gli alimenti sono quelli del clustering (non cotti, senza bevande alcoliche):
la PCA in grammi usa anche alcool e fibra su tutti i non cotti, ma
standardizzando l'alcool (quasi sempre 0) prenderebbe da solo una componente.
Qui PCA e clustering standardizzati lavorano sugli stessi valori.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.pca
    python -m analisi.macro.standardizzato.pca --cartella-output <dir>

Produce nella cartella di output (default
``data/analysis/macronutrienti/standardizzato/pca``):

- ``punteggi.csv``: per alimento categoria, valori in grammi, valori standardizzati, punteggi;
- ``componenti.csv``: per componente varianza spiegata, loadings e correlazioni con le variabili;
- ``loadings.xlsx``: loadings e correlazioni con una colonna per componente;
- ``errori.json``: alimenti esclusi con il motivo, per nutriente;
- ``riepilogo.json``: parametri, standardizzazione, conteggi, correlazioni, risultati, stato finale;
- ``grafici/biplot_pc1_pc2.png``, ``grafici/varianza_spiegata.png``,
  ``grafici/biplot_3d_pc1_pc2_pc3.html``.

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/standardizzato/.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

from analisi.comune.excel_loadings import NOTA_STANDARDIZZATI as NOTA_EXCEL, scrivi_excel_loadings
from analisi.comune.output import percorsi_leggibili, scrivi_json
from analisi.macro.pca.grafici import biplot, grafico_varianza_spiegata
from analisi.macro.pca.grafici_interattivi import biplot_3d
from analisi.macro.standardizzato.caricamento import (
    CARTELLA_BASE_OUTPUT,
    DatiMacroStandardizzati,
    carica_macro_standardizzati,
)
from analisi.macro.standardizzato.comune import NOTA_STANDARDIZZATI, riepilogo_dati, scrivi_errori
from analisi.minerali.pca.calcolo import (
    QUOTA_FRECCE,
    QUOTA_VICINANZA,
    esegui_pca_standardizzata,
    fattore_scala_frecce,
    gruppi_estremi,
)


CARTELLA_OUTPUT_PREDEFINITA = CARTELLA_BASE_OUTPUT / "pca"
NUMERO_ETICHETTE_BIPLOT = 10
TITOLO_BIPLOT = "PCA dei macronutrienti (standardizzati): biplot PC1–PC2"
TITOLO_BIPLOT_3D = "PCA dei macronutrienti (standardizzati): biplot 3D PC1–PC2–PC3"
TITOLO_VARIANZA = "PCA dei macronutrienti standardizzati: varianza spiegata al variare del numero di componenti"
NOTA_BIPLOT_3D = (
    "PCA su valori in g per 100 g standardizzati (media 0, deviazione standard 1); "
    "al passaggio del mouse i valori in grammi. Stessa scala sui tre assi."
)


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_punteggi": cartella / "punteggi.csv",
        "csv_componenti": cartella / "componenti.csv",
        "xlsx_loadings": cartella / "loadings.xlsx",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "grafici": {
            "biplot": cartella / "grafici" / "biplot_pc1_pc2.png",
            "varianza": cartella / "grafici" / "varianza_spiegata.png",
            "biplot_3d": cartella / "grafici" / "biplot_3d_pc1_pc2_pc3.html",
        },
    }


def _nomi_componenti(numero) -> list[str]:
    return [f"PC{k}" for k in range(1, numero + 1)]


def tabella_punteggi(dati: DatiMacroStandardizzati, punteggi) -> pd.DataFrame:
    tabella = dati.tabella_valori()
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


def esegui_analisi_pca(dati: DatiMacroStandardizzati, cartella_output) -> dict:
    """Esegue la PCA sui valori standardizzati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    variabili = dati.variabili
    codici = dati.codici
    conteggi = scrivi_errori(dati, percorsi["json_errori"])

    riepilogo = {
        "tipo_analisi": "analisi delle componenti principali (PCA) su dati standardizzati",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "implementazione": f"sklearn.decomposition.PCA (scikit-learn {sklearn.__version__}), svd_solver='full'",
        "centrato": True,
        **riepilogo_dati(dati, conteggi),
        "percorsi": percorsi_leggibili(percorsi),
    }

    def chiudi(stato, motivo=None):
        scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(codici) < 2:
        motivo = "Dopo le esclusioni restano meno di due alimenti."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        originali = dati.valori_originali
        risultato = esegui_pca_standardizzata(originali)
        if not (np.allclose(risultato.medie, dati.medie)
                and np.allclose(risultato.deviazioni_standard, dati.deviazioni_standard)):
            raise RuntimeError("La standardizzazione della PCA differisce da quella dei dati.")
        pca = risultato.pca
        correlazioni = np.corrcoef(originali, rowvar=False)
        riepilogo["matrice_correlazione"] = {
            a: {b: float(correlazioni[i, j]) for j, b in enumerate(variabili)}
            for i, a in enumerate(variabili)
        }

        fattore = fattore_scala_frecce(pca.punteggi, pca.componenti)
        estremi = gruppi_estremi(pca.punteggi, NUMERO_ETICHETTE_BIPLOT)

        punteggi = tabella_punteggi(dati, pca.punteggi)
        componenti = tabella_componenti(risultato, variabili)
        percorsi["csv_punteggi"].parent.mkdir(parents=True, exist_ok=True)
        punteggi.to_csv(percorsi["csv_punteggi"], index=False, encoding="utf-8")
        componenti.to_csv(percorsi["csv_componenti"], index=False, encoding="utf-8")
        scrivi_excel_loadings(
            componenti, percorsi["xlsx_loadings"], titolo="PCA Macronutrienti standardizzati",
            nota_dati=NOTA_EXCEL,
        )

        correlazioni_pc = risultato.correlazioni_variabili_componenti()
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
                for k, nome in enumerate(_nomi_componenti(len(pca.varianza_spiegata)))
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
                    "nome_alimento": str(dati.nomi[i]),
                    "PC1": float(pca.punteggi[i, 0]),
                    "PC2": float(pca.punteggi[i, 1]),
                }
                for i in gruppo
            ]
            for gruppo in estremi
        ]

        nessuno_imputato = np.zeros(len(codici), dtype=bool)
        _, etichettati = biplot(
            pca.punteggi, pca.componenti, pca.rapporto_varianza_spiegata, variabili,
            dati.categorie, dati.nomi, nessuno_imputato, percorsi["grafici"]["biplot"],
            fattore_frecce=fattore, gruppi_etichette=estremi, titolo=TITOLO_BIPLOT,
            nota_valori=NOTA_STANDARDIZZATI,
        )
        riepilogo["biplot"]["gruppi_etichettati"] = [
            {"etichettato": etichettato, "alimenti": alimenti}
            for etichettato, alimenti in zip(etichettati, gruppi)
        ]
        grafico_varianza_spiegata(
            pca.rapporto_varianza_spiegata, percorsi["grafici"]["varianza"], titolo=TITOLO_VARIANZA,
        )

        fattore_3d = fattore_scala_frecce(pca.punteggi, pca.componenti, assi=(0, 1, 2))
        biplot_3d(
            pca.punteggi, pca.componenti, pca.rapporto_varianza_spiegata, variabili,
            dati.categorie, dati.nomi, originali, nessuno_imputato, percorsi["grafici"]["biplot_3d"],
            fattore_frecce=fattore_3d, titolo=TITOLO_BIPLOT_3D, nota_valori=NOTA_BIPLOT_3D,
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
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cartella-output", type=Path, default=CARTELLA_OUTPUT_PREDEFINITA,
        help="cartella dei risultati (default: data/analysis/macronutrienti/standardizzato/pca)",
    )
    argomenti = parser.parse_args(argv)

    riepilogo = esegui_analisi_pca(carica_macro_standardizzati(), argomenti.cartella_output)
    componenti = riepilogo["risultati"]["componenti"]
    print(
        f"PCA standardizzata completata: {riepilogo['numero_alimenti_utilizzati']} alimenti, "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati. "
        f"PC1 {componenti['PC1']['percentuale_varianza_spiegata']:.1f} %, "
        f"PC1+PC2 {componenti['PC2']['percentuale_varianza_cumulata']:.1f} %. "
        f"Output in {argomenti.cartella_output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
