"""PCA degli embedding delle chiavi degli alimenti (nome + descrizione del sapore).

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.semantica.pca.pca
    python -m analisi.semantica.pca.pca --componenti-grafico 40 --componenti-punteggi 10

Produce nella cartella di output (default ``data/analysis/semantica/pca``):

- ``componenti.csv``: per componente varianza spiegata, percentuale e cumulata (senza loadings);
- ``punteggi.csv``: per chiave i punteggi sulle prime componenti;
- ``errori.json``: chiavi escluse con il motivo;
- ``riepilogo.json``: parametri, conteggi, componenti per soglia di varianza, stato finale;
- ``grafici/varianza_spiegata.png``: prime N componenti, come nei macronutrienti;
- ``grafici/varianza_cumulata.png``: cumulata su tutte le componenti con le soglie;
- ``grafici/proiezione_3d_pc1_pc2_pc3.html``: proiezione 3D interattiva delle chiavi
  (senza frecce dei loadings, prive di significato per gli embedding).

Le scelte sono descritte in docs/analisi_semantica/pca/.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import sklearn

from analisi.comune.output import percorsi_relativi
from analisi.macro.pca.calcolo import esegui_pca
from analisi.semantica.clustering_gerarchico.caricamento import (
    DESCRIZIONE_MOTIVI,
    DatiEmbeddingChiavi,
    carica_embedding_chiavi,
)
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO
from analisi.semantica.pca.calcolo import SOGLIE_PREDEFINITE, componenti_per_soglia
from analisi.semantica.pca.grafici import grafico_varianza_cumulata, grafico_varianza_spiegata_prime
from analisi.semantica.pca.grafici_interattivi import proiezione_3d


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_OUTPUT_PREDEFINITA = RADICE_PROGETTO / "data" / "analysis" / "semantica" / "pca"
COMPONENTI_GRAFICO = 30
COMPONENTI_PUNTEGGI = 10
SOGLIA_RIDUZIONE = 0.90
"""Soglia indicata nel riepilogo come possibile riduzione prima del clustering."""


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_componenti": cartella / "componenti.csv",
        "csv_punteggi": cartella / "punteggi.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "grafici": {
            "varianza": cartella / "grafici" / "varianza_spiegata.png",
            "cumulata": cartella / "grafici" / "varianza_cumulata.png",
            "proiezione_3d": cartella / "grafici" / "proiezione_3d_pc1_pc2_pc3.html",
        },
    }


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)


def _nomi_componenti(numero) -> list[str]:
    return [f"PC{k}" for k in range(1, numero + 1)]


def _chiave_soglia(soglia) -> str:
    return f"{soglia * 100:g}%"


def tabella_componenti(risultato) -> pd.DataFrame:
    return pd.DataFrame({
        "componente": _nomi_componenti(len(risultato.varianza_spiegata)),
        "varianza_spiegata": risultato.varianza_spiegata,
        "percentuale_varianza_spiegata": risultato.rapporto_varianza_spiegata * 100,
        "percentuale_varianza_cumulata": risultato.rapporto_cumulato * 100,
    })


def tabella_punteggi(dati: DatiEmbeddingChiavi, punteggi, numero) -> pd.DataFrame:
    tabella = dati.chiavi[["id_chiave", "nome", "numero_alimenti"]].reset_index(drop=True).copy()
    for j, nome in enumerate(_nomi_componenti(min(numero, punteggi.shape[1]))):
        tabella[nome] = punteggi[:, j]
    return tabella


def esegui_analisi_pca(
    dati: DatiEmbeddingChiavi, cartella_output, *,
    componenti_grafico=COMPONENTI_GRAFICO, componenti_punteggi=COMPONENTI_PUNTEGGI,
    soglie=SOGLIE_PREDEFINITE,
) -> dict:
    """Esegue la PCA sugli embedding già caricati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``, che viene scritto
    anche in caso di errore, con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    numero_chiavi = len(dati.chiavi)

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
        "tipo_analisi": "analisi delle componenti principali (PCA)",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "implementazione": f"sklearn.decomposition.PCA (scikit-learn {sklearn.__version__}), svd_solver='full'",
        "oggetto": "chiavi degli alimenti (un embedding per chiave)",
        "modello_embedding": dati.modello,
        "digest_modello": dati.digest_modello,
        "dimensione_embedding": int(dati.vettori.shape[1]) if dati.vettori.size else None,
        "normalizzazione": "L2 (norma 1 per vettore)",
        "standardizzato": False,
        "centrato": True,
        "numero_chiavi_catalogo": dati.numero_chiavi_catalogo,
        "numero_chiavi_escluse": len(dati.escluse),
        "numero_chiavi_utilizzate": numero_chiavi,
        "numero_alimenti_coperti": int(dati.chiavi["numero_alimenti"].sum()) if numero_chiavi else 0,
        "esclusi_per_motivo": dict(Counter(v["motivo"] for v in dati.escluse)),
        "componenti_nel_grafico": componenti_grafico,
        "componenti_nei_punteggi": componenti_punteggi,
        "percorsi": {
            nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
            for nome, p in percorsi.items()
        },
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if numero_chiavi < 2:
        motivo = "Restano meno di due chiavi con embedding."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    if componenti_grafico < 1 or componenti_punteggi < 1:
        motivo = "componenti_grafico e componenti_punteggi devono essere almeno 1."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        risultato = esegui_pca(dati.vettori)
        per_soglia = componenti_per_soglia(risultato.rapporto_varianza_spiegata, soglie)

        percorsi["csv_componenti"].parent.mkdir(parents=True, exist_ok=True)
        tabella_componenti(risultato).to_csv(percorsi["csv_componenti"], index=False, encoding="utf-8")
        tabella_punteggi(dati, risultato.punteggi, componenti_punteggi).to_csv(
            percorsi["csv_punteggi"], index=False, encoding="utf-8",
        )

        numero_componenti = len(risultato.varianza_spiegata)
        nomi_pc = _nomi_componenti(numero_componenti)
        cumulata = risultato.rapporto_cumulato
        riepilogo["risultati"] = {
            "numero_componenti": numero_componenti,
            "nota_numero_componenti": (
                "min(chiavi, dimensioni); dopo la centratura il rango è al più chiavi − 1, "
                "quindi l'ultima componente ha varianza praticamente nulla"
            ),
            "varianza_totale": risultato.varianza_totale,
            "nota_varianza": "varianze con denominatore n − 1, come in scikit-learn",
            "scomposizione_varianza_verificata": True,
            "scarto_scomposizione_varianza": risultato.scarto_scomposizione_varianza,
            "componenti_per_soglia": {_chiave_soglia(s): k for s, k in per_soglia.items()},
            "percentuale_cumulata_prime_componenti": {
                str(k): float(cumulata[k - 1] * 100)
                for k in (1, 2, 3, 5, 10, 20, 30, 50, 100) if k <= numero_componenti
            },
            "riduzione_suggerita_prima_del_clustering": {
                "soglia": _chiave_soglia(SOGLIA_RIDUZIONE),
                "numero_componenti": per_soglia.get(SOGLIA_RIDUZIONE),
                "nota": (
                    "indicazione, non applicata: il clustering semantico usa ancora "
                    "gli embedding completi"
                ),
            },
            "componenti": {
                nome: {
                    "varianza_spiegata": float(risultato.varianza_spiegata[k]),
                    "percentuale_varianza_spiegata": float(risultato.rapporto_varianza_spiegata[k] * 100),
                    "percentuale_varianza_cumulata": float(cumulata[k] * 100),
                }
                for k, nome in enumerate(nomi_pc[:componenti_grafico])
            },
            "nota_componenti": (
                f"elencate le prime {min(componenti_grafico, numero_componenti)}; "
                "tutte sono in componenti.csv"
            ),
        }

        grafico_varianza_spiegata_prime(
            risultato.rapporto_varianza_spiegata, percorsi["grafici"]["varianza"],
            numero_componenti=componenti_grafico,
        )
        grafico_varianza_cumulata(
            risultato.rapporto_varianza_spiegata, percorsi["grafici"]["cumulata"],
            soglie_raggiunte=per_soglia,
        )
        if numero_componenti >= 3:
            proiezione_3d(
                risultato.punteggi, risultato.rapporto_varianza_spiegata, dati.chiavi["nome"],
                dati.chiavi["numero_alimenti"], percorsi["grafici"]["proiezione_3d"],
            )
            riepilogo["proiezione_3d"] = {
                "creato": True,
                "percentuale_varianza_rappresentata": float(cumulata[2] * 100),
                "nota": "solo punti delle chiavi: i loadings degli embedding non sono interpretabili",
                "percorso": str(percorsi["grafici"]["proiezione_3d"]),
            }
        else:
            riepilogo["proiezione_3d"] = {"creato": False, "motivo": "meno di tre componenti principali"}
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO,
                        help=f"modello degli embedding (default: {MODELLO_PREDEFINITO})")
    parser.add_argument("--componenti-grafico", type=int, default=COMPONENTI_GRAFICO,
                        help=f"componenti nel grafico della varianza spiegata (default: {COMPONENTI_GRAFICO})")
    parser.add_argument("--componenti-punteggi", type=int, default=COMPONENTI_PUNTEGGI,
                        help=f"componenti salvate in punteggi.csv (default: {COMPONENTI_PUNTEGGI})")
    parser.add_argument("--cartella-output", type=Path, default=CARTELLA_OUTPUT_PREDEFINITA,
                        help="cartella dei risultati (default: data/analysis/semantica/pca)")
    argomenti = parser.parse_args(argv)

    dati = carica_embedding_chiavi(modello=argomenti.modello)
    riepilogo = esegui_analisi_pca(
        dati, argomenti.cartella_output,
        componenti_grafico=argomenti.componenti_grafico,
        componenti_punteggi=argomenti.componenti_punteggi,
    )
    soglie = ", ".join(
        f"{s} con {k} componenti" for s, k in riepilogo["risultati"]["componenti_per_soglia"].items()
    )
    print(
        f"PCA completata: {riepilogo['numero_chiavi_utilizzate']} chiavi, "
        f"{riepilogo['risultati']['numero_componenti']} componenti, "
        f"{riepilogo['numero_chiavi_escluse']} escluse. Varianza cumulata: {soglie}. "
        f"Output in {argomenti.cartella_output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
