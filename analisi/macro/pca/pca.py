"""PCA degli alimenti non cotti su proteine, lipidi, carboidrati disponibili, alcool e fibra totale.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.pca.pca
    python -m analisi.macro.pca.pca --cartella-output <dir>

Produce nella cartella di output (default ``data/analysis/macronutrienti/pca``):

- ``punteggi.csv``: per alimento categoria, valori usati, flag di imputazione, punteggi;
- ``componenti.csv``: per componente varianza spiegata e loadings;
- ``loadings.xlsx``: loadings con una colonna per componente, per confrontarle, e varianza spiegata;
- ``errori.json``: alimenti esclusi con il motivo, per nutriente;
- ``riepilogo.json``: parametri, conteggi, imputazioni, risultati, stato finale;
- ``grafici/biplot_pc1_pc2.png`` e ``grafici/varianza_spiegata.png``;
- ``grafici/biplot_3d_pc1_pc2_pc3.html``: biplot 3D interattivo (con almeno tre componenti).

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/pca/.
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

from analisi.comune.output import percorsi_relativi
from analisi.comune.excel_loadings import scrivi_excel_loadings
from analisi.macro.pca.calcolo import (
    QUOTA_FRECCE,
    QUOTA_VICINANZA,
    esegui_pca,
    fattore_scala_frecce,
    gruppi_estremi,
    imputa_mediana_per_categoria,
)
from analisi.macro.pca.caricamento import (
    DESCRIZIONE_MOTIVI,
    NUTRIENTI_IMPUTABILI,
    VALORE_TRACCE,
    DatiPCA,
    carica_dati_pca,
)
from analisi.macro.pca.grafici import biplot, grafico_varianza_spiegata
from analisi.macro.pca.grafici_interattivi import biplot_3d


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_OUTPUT_PREDEFINITA = RADICE_PROGETTO / "data" / "analysis" / "macronutrienti" / "pca"
NOTA_MACRO = (
    "PCA su dati non standardizzati (g per 100 g): i nutrienti con varianza maggiore "
    "pesano di più sulle componenti."
)
NUMERO_ETICHETTE_BIPLOT = 10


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


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def statistiche_descrittive(valori: pd.DataFrame, nutrienti, numero_tracce) -> dict:
    """Media, deviazione standard (n), minimo, massimo, quota della varianza totale per nutriente.

    La quota mostra quanto ciascun nutriente pesa nella PCA non standardizzata
    (somma delle quote = 1). Calcolate sui valori usati, cioè dopo l'imputazione.
    """
    matrice = valori[list(nutrienti)].to_numpy(dtype=float)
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
            "alimenti_con_tracce": int(numero_tracce.get(nome, 0)),
        }
        for j, nome in enumerate(nutrienti)
    }


def _nomi_componenti(numero) -> list[str]:
    return [f"PC{k}" for k in range(1, numero + 1)]


def tabella_punteggi(valori: pd.DataFrame, nutrienti, imputati, punteggi) -> pd.DataFrame:
    tabella = valori[["codice_alimento", "nome_alimento", "categoria", *nutrienti]].copy()
    tabella.insert(3, "fibra_imputata", np.asarray(imputati, dtype=bool))
    for j, nome in enumerate(_nomi_componenti(punteggi.shape[1])):
        tabella[nome] = punteggi[:, j]
    return tabella


def tabella_componenti(risultato, nutrienti) -> pd.DataFrame:
    tabella = pd.DataFrame({
        "componente": _nomi_componenti(len(risultato.varianza_spiegata)),
        "varianza_spiegata": risultato.varianza_spiegata,
        "percentuale_varianza_spiegata": risultato.rapporto_varianza_spiegata * 100,
        "percentuale_varianza_cumulata": risultato.rapporto_cumulato * 100,
    })
    for j, nutriente in enumerate(nutrienti):
        tabella[f"loading {nutriente}"] = risultato.componenti[:, j]
    return tabella


def esegui_analisi_pca(dati: DatiPCA, cartella_output) -> dict:
    """Imputa, esegue la PCA sui dati già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``. Il riepilogo viene
    scritto anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    nutrienti = dati.nutrienti
    codici = dati.valori["codice_alimento"].astype(str).tolist()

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
        "tipo_analisi": "analisi delle componenti principali (PCA)",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "implementazione": f"sklearn.decomposition.PCA (scikit-learn {sklearn.__version__}), svd_solver='full'",
        "standardizzato": False,
        "centrato": True,
        "unita": "g per 100 g di parte edibile",
        "nutrienti": nutrienti,
        "valore_tracce": VALORE_TRACCE,
        "numero_alimenti_anagrafica": dati.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": dati.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": dati.numero_alimenti_anagrafica - dati.numero_alimenti_cotti,
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(codici),
        "esclusi_per_motivo": dict(Counter(v["motivo"] for v in dati.esclusi)),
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
        imputabili = [n for n in NUTRIENTI_IMPUTABILI if n in nutrienti]
        non_imputabili = [n for n in nutrienti if n not in imputabili]
        if dati.valori[non_imputabili].isna().any().any():
            raise ValueError("Valori mancanti in nutrienti non imputabili.")
        imputati = dati.valori[imputabili].isna().any(axis=1).to_numpy()
        valori, mediane, imputazioni = imputa_mediana_per_categoria(dati.valori, imputabili)
        riepilogo["imputazione"] = {
            "metodo": "mediana dei valori osservati nella categoria dell'alimento",
            "nutrienti_imputabili": imputabili,
            "numero_valori_imputati": len(imputazioni),
            "numero_alimenti_con_valori_imputati": int(imputati.sum()),
            "conteggio_per_motivo": dict(Counter(v["motivo"] for v in dati.da_imputare)),
            "mediane_per_categoria": mediane,
            "valori_imputati": imputazioni,
        }
        riepilogo["statistiche_descrittive"] = statistiche_descrittive(
            valori, nutrienti, dati.numero_tracce
        )

        risultato = esegui_pca(valori[nutrienti].to_numpy(dtype=float))
        fattore = fattore_scala_frecce(risultato.punteggi, risultato.componenti)
        estremi = gruppi_estremi(risultato.punteggi, NUMERO_ETICHETTE_BIPLOT)

        punteggi = tabella_punteggi(valori, nutrienti, imputati, risultato.punteggi)
        componenti = tabella_componenti(risultato, nutrienti)
        percorsi["csv_punteggi"].parent.mkdir(parents=True, exist_ok=True)
        punteggi.to_csv(percorsi["csv_punteggi"], index=False, encoding="utf-8")
        componenti.to_csv(percorsi["csv_componenti"], index=False, encoding="utf-8")
        scrivi_excel_loadings(
            componenti, percorsi["xlsx_loadings"], titolo="PCA Macronutrienti", nota_dati=NOTA_MACRO,
        )

        nomi_pc = _nomi_componenti(len(risultato.varianza_spiegata))
        riepilogo["risultati"] = {
            "varianza_totale": risultato.varianza_totale,
            "nota_varianza": "varianze con denominatore n − 1, come in scikit-learn",
            "scomposizione_varianza_verificata": True,
            "scarto_scomposizione_varianza": risultato.scarto_scomposizione_varianza,
            "componenti": {
                nome: {
                    "varianza_spiegata": float(risultato.varianza_spiegata[k]),
                    "percentuale_varianza_spiegata": float(risultato.rapporto_varianza_spiegata[k] * 100),
                    "percentuale_varianza_cumulata": float(risultato.rapporto_cumulato[k] * 100),
                    "loadings": {
                        nutriente: float(risultato.componenti[k, j])
                        for j, nutriente in enumerate(nutrienti)
                    },
                }
                for k, nome in enumerate(nomi_pc)
            },
            "media_variabili": dict(zip(nutrienti, map(float, risultato.media))),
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
            "gruppi_etichettati": [
                [
                    {
                        "codice_alimento": codici[i],
                        "nome_alimento": str(valori["nome_alimento"].iloc[i]),
                        "PC1": float(risultato.punteggi[i, 0]),
                        "PC2": float(risultato.punteggi[i, 1]),
                    }
                    for i in gruppo
                ]
                for gruppo in estremi
            ],
        }

        _, etichettati = biplot(
            risultato.punteggi, risultato.componenti, risultato.rapporto_varianza_spiegata,
            nutrienti, valori["categoria"].tolist(), valori["nome_alimento"].tolist(), imputati,
            percorsi["grafici"]["biplot"], fattore_frecce=fattore, gruppi_etichette=estremi,
            titolo="PCA dei macronutrienti: biplot PC1–PC2",
        )
        riepilogo["biplot"]["gruppi_etichettati"] = [
            {"etichettato": etichettato, "alimenti": alimenti}
            for etichettato, alimenti in zip(etichettati, riepilogo["biplot"]["gruppi_etichettati"])
        ]
        grafico_varianza_spiegata(risultato.rapporto_varianza_spiegata, percorsi["grafici"]["varianza"])

        if risultato.punteggi.shape[1] >= 3:
            fattore_3d = fattore_scala_frecce(risultato.punteggi, risultato.componenti, assi=(0, 1, 2))
            biplot_3d(
                risultato.punteggi, risultato.componenti, risultato.rapporto_varianza_spiegata,
                nutrienti, valori["categoria"].tolist(), valori["nome_alimento"].tolist(),
                valori[nutrienti].to_numpy(dtype=float), imputati, percorsi["grafici"]["biplot_3d"],
                fattore_frecce=fattore_3d, titolo="PCA dei macronutrienti: biplot 3D PC1–PC2–PC3",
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
            riepilogo["biplot_3d"] = {
                "creato": False,
                "motivo": "meno di tre componenti principali",
            }
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--cartella-output", type=Path, default=None,
        help="cartella dei risultati (default: data/analysis/macronutrienti/pca)",
    )
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_OUTPUT_PREDEFINITA

    dati = carica_dati_pca()
    riepilogo = esegui_analisi_pca(dati, cartella)
    componenti = riepilogo["risultati"]["componenti"]
    print(
        f"PCA completata: {riepilogo['numero_alimenti_utilizzati']} alimenti, "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati, "
        f"{riepilogo['imputazione']['numero_valori_imputati']} valori imputati. "
        f"PC1 {componenti['PC1']['percentuale_varianza_spiegata']:.1f} %, "
        f"PC1+PC2 {componenti['PC2']['percentuale_varianza_cumulata']:.1f} %. "
        f"Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
