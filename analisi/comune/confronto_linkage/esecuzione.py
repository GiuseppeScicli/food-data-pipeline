"""Esecuzione del confronto complete vs ward, comune a minerali e aminoacidi.

Stesso procedimento del confronto k-means vs gerarchico dei macronutrienti, di
cui riusa i calcoli (ARI, AMI, quota concordante, contingenze, abbinamento
ungherese, Jaccard). Le partizioni dei due linkage sono ricalcolate dai dati
con la funzione ``costruisci_storia`` dell'Excel del clustering di ciascuna
analisi (stessa numerazione e stessi colori). Prima di confrontarle si verifica che:

- a ogni K ogni metodo abbia K cluster non vuoti sugli stessi alimenti;
- le composizioni coincidano con ``fusioni_clustering.csv`` di ciascun metodo,
  se esiste (altrimenti il confronto viene eseguito e la mancanza segnalata; se
  differiscono l'esecuzione si blocca).

Ciò che cambia tra le analisi (testi, etichette delle colonne, unità) sta in
``ProfiloConfronto``; i moduli ``confronto.py`` di minerali e aminoacidi
preparano i dati e il profilo e chiamano ``esegui_confronto``.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sklearn

from analisi.comune.confronto_linkage.excel_abbinamenti import (
    percorso_excel as percorso_excel_abbinamenti,
    scrivi_excel_abbinamenti,
)
from analisi.comune.confronto_linkage.excel_confronto import (
    TITOLO as TITOLO_EXCEL,
    percorso_excel,
    scrivi_excel,
)
from analisi.comune.confronto_linkage.grafici_interattivi import EtichetteGrafico3D, pagina_confronto_3d
from analisi.comune.confronto_linkage.stati import METODO_COLONNE, METODO_RIGHE, coppia_leggibile
from analisi.comune.output import scrivi_json
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import (
    METODO_AMI,
    SOGLIA_JACCARD_DEBOLE,
    abbinamenti_per_k,
    ami,
    ari,
    confronta_per_k,
    etichette_da_composizione,
    matrice_indice,
)
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto import commit_git
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_confronto import testo_soglie
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.grafici import grafico_ari_ami
from analisi.macro.clustering.gerarchico.excel_cluster import verifica_con_csv, verifica_storia
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.minerali.pca.calcolo import esegui_pca_standardizzata


K_MAX_3D = 16
CSV_ASSENTE = "assente"
CONTROLLO_NON_RICHIESTO = "non_richiesto"


@dataclass(frozen=True)
class ProfiloConfronto:
    """Testi, etichette e unità con cui un'analisi presenta il confronto."""

    descrizione_dati: str
    """Voce ``dati`` del riepilogo."""
    variabili_standardizzate: str
    """Per i metadati dell'Excel, per esempio ``"minerali standardizzati"``."""
    nome_elenco_variabili: str
    """Chiave dei metadati con l'elenco delle variabili, per esempio ``"Minerali"``."""
    titolo_grafico: str
    """Titolo del grafico di ARI e AMI."""
    nota_grafico_3d: str
    """Nota del riepilogo sugli assi della pagina 3D."""
    unita: str
    """Unità dei valori originali nelle note degli Excel, per esempio ``"mg per 100 g"``."""
    etichetta: Callable[[str], str]
    """Variabile → intestazione delle colonne dell'Excel degli abbinamenti, unità compresa."""
    testi_3d: EtichetteGrafico3D
    """Testi della pagina 3D."""


def k_max_3d(k_max) -> int:
    return min(k_max, K_MAX_3D)


def percorsi_output(cartella, k_min, k_max) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "excel": percorso_excel(cartella, k_min, k_max),
        "grafico": cartella / "grafici" / "ari_ami_per_k.png",
        "excel_abbinamenti": percorso_excel_abbinamenti(cartella, k_min, k_max),
        "html_3d": cartella / "grafici" / f"confronto_3d_K{k_min}_K{k_max_3d(k_max)}.html",
        "json_riepilogo": cartella / "riepilogo.json",
    }


def partizioni_per_k(codici, costruisci_storia, k_min, k_max, *, csv_per_metodo=None):
    """Ricalcola, verifica e converte in etichette le partizioni dei due linkage per K = k_min..k_max.

    ``costruisci_storia(k_max, metodo)`` restituisce la storia delle divisioni
    di un linkage. Restituisce (etichette complete per K, etichette ward per K,
    esiti delle verifiche sui CSV).
    """
    csv_per_metodo = csv_per_metodo or {}
    codici = [str(c) for c in codici]
    partizioni, verifiche = {}, {}
    for metodo in (METODO_RIGHE, METODO_COLONNE):
        storia = costruisci_storia(k_max, metodo)
        verifica_storia(storia, codici)
        percorso_csv = csv_per_metodo.get(metodo)
        verifiche[f"csv_{metodo}"] = (
            CONTROLLO_NON_RICHIESTO if percorso_csv is None else verifica_con_csv(storia, percorso_csv)
        )
        partizioni[metodo] = {
            voce["k"]: etichette_da_composizione(voce["composizione"], codici)
            for voce in storia if k_min <= voce["k"] <= k_max
        }
    return partizioni[METODO_RIGHE], partizioni[METODO_COLONNE], verifiche


def esegui_confronto(
    *, codici, nomi, variabili, valori, costruisci_storia, profilo: ProfiloConfronto,
    cartella_output, k_min, k_max, csv_per_metodo=None,
) -> dict:
    """Esegue il confronto e salva i due Excel, i due grafici e il riepilogo.

    ``valori`` sono i valori originali (non standardizzati), una riga per
    alimento nell'ordine di ``codici`` e ``nomi``, una colonna per variabile.
    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in
    caso di errore con stato ``non_eseguito`` o ``fallito``. Excel e grafici
    sono scritti solo se tutte le verifiche sono superate.
    """
    percorsi = percorsi_output(cartella_output, k_min, k_max)
    csv_per_metodo = csv_per_metodo or {}
    codici = [str(c) for c in codici]
    nomi = list(nomi)
    variabili = list(variabili)
    valori = np.asarray(valori, dtype=float)
    riepilogo = {
        "tipo_analisi": f"confronto gerarchico {METODO_RIGHE} vs {METODO_COLONNE}",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit_git": commit_git(),
        "k_minimo": k_min,
        "k_massimo": k_max,
        "metodi": {"righe": METODO_RIGHE, "colonne": METODO_COLONNE},
        "dati": profilo.descrizione_dati,
        "indici": {
            "ari": "sklearn.metrics.adjusted_rand_score",
            "ami": f"sklearn.metrics.adjusted_mutual_info_score (average_method='{METODO_AMI}')",
            "quota_concordante": "abbinamento uno a uno dei cluster con assegnazione ungherese",
        },
        "lettura_convenzionale": testo_soglie(),
        "soglia_jaccard_abbinamento_debole": SOGLIA_JACCARD_DEBOLE,
        "versione_scikit_learn": sklearn.__version__,
        "numero_alimenti_utilizzati": len(codici),
        "csv_fusioni": {metodo: (None if p is None else str(p)) for metodo, p in csv_per_metodo.items()},
        "percorsi": {nome: str(p) for nome, p in percorsi.items()},
    }

    def chiudi(stato, motivo=None):
        scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    for nome, valore in (("k_min", k_min), ("k_max", k_max)):
        if isinstance(valore, bool) or not isinstance(valore, int):
            motivo = f"{nome} deve essere un intero."
            chiudi("non_eseguito", motivo)
            raise ValueError(motivo)
    limite = min(len(PALETTE), len(codici) - 1)
    if not 2 <= k_min <= k_max <= limite:
        motivo = f"Serve 2 <= k_min <= k_max <= {limite} (colori disponibili e alimenti − 1)."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        complete, ward, verifiche = partizioni_per_k(
            codici, costruisci_storia, k_min, k_max, csv_per_metodo=csv_per_metodo
        )
        riepilogo["verifiche"] = verifiche
        voci = confronta_per_k(complete, ward)
        matrice_ari = matrice_indice(complete, ward, ari)
        matrice_ami = matrice_indice(complete, ward, ami)
        matrice_ari.index.name, matrice_ari.columns.name = f"K {METODO_RIGHE}", f"K {METODO_COLONNE}"
        matrice_ami.index.name, matrice_ami.columns.name = f"K {METODO_RIGHE}", f"K {METODO_COLONNE}"
        riepilogo["indici_per_k"] = [
            {
                "k": voce["k"],
                "ari": voce["ari"],
                "ami": voce["ami"],
                "interpretazione_ari": voce["interpretazione_ari"],
                "interpretazione_ami": voce["interpretazione_ami"],
                "quota_concordante": voce["quota_concordante"],
                f"numerosita_{METODO_RIGHE}": voce["numerosita_kmeans"],
                f"numerosita_{METODO_COLONNE}": voce["numerosita_gerarchico"],
            }
            for voce in voci
        ]
        massimo_ari = max(voci, key=lambda voce: voce["ari"])
        massimo_ami = max(voci, key=lambda voce: voce["ami"])
        riepilogo["k_ari_massimo"] = {"k": massimo_ari["k"], "ari": massimo_ari["ari"]}
        riepilogo["k_ami_massimo"] = {"k": massimo_ami["k"], "ami": massimo_ami["ami"]}

        descrizione = f"distanza euclidea, {profilo.variabili_standardizzate}"
        metadati = {
            "Titolo": TITOLO_EXCEL,
            "Eseguito il (UTC)": riepilogo["eseguito_il"],
            "Commit Git": riepilogo["commit_git"],
            "K confrontati": f"da {k_min} a {k_max}",
            "Alimenti confrontati": len(codici),
            "Righe": f"gerarchico, linkage {METODO_RIGHE}, {descrizione}",
            "Colonne": f"gerarchico, linkage {METODO_COLONNE}, {descrizione}",
            profilo.nome_elenco_variabili: ", ".join(variabili),
            "ARI": riepilogo["indici"]["ari"],
            "AMI": riepilogo["indici"]["ami"],
            "Quota concordante": riepilogo["indici"]["quota_concordante"],
            "Lettura convenzionale": riepilogo["lettura_convenzionale"],
            "Versione scikit-learn": sklearn.__version__,
            **{f"Verifica con fusioni_clustering.csv ({m})": verifiche[f"csv_{m}"]
               for m in (METODO_RIGHE, METODO_COLONNE)},
        }
        riepilogo["numero_fogli_excel"] = scrivi_excel(voci, matrice_ari, matrice_ami, metadati, percorsi["excel"])
        grafico_ari_ami(voci, percorsi["grafico"], titolo=profilo.titolo_grafico)

        abbinamenti = abbinamenti_per_k(complete, ward, valori)
        riepilogo["abbinamenti_per_k"] = [
            {
                "k": k,
                "coppie": [coppia_leggibile(c) for c in coppie],
                "numero_coppie_deboli": sum(c["debole"] for c in coppie),
            }
            for k, coppie in sorted(abbinamenti.items())
        ]
        riepilogo["numero_fogli_excel_abbinamenti"] = scrivi_excel_abbinamenti(
            abbinamenti, codici, nomi, valori, [profilo.etichetta(v) for v in variabili],
            percorsi["excel_abbinamenti"], unita=profilo.unita,
        )
        abbinamenti_3d = {k: coppie for k, coppie in abbinamenti.items() if k <= K_MAX_3D}
        if abbinamenti_3d and len(variabili) >= 3:
            pca = esegui_pca_standardizzata(valori).pca
            titoli_assi = [
                f"PC{j + 1} ({pca.rapporto_varianza_spiegata[j] * 100:.1f} %)".replace(".", ",")
                for j in range(3)
            ]
            pagina_confronto_3d(
                abbinamenti_3d, pca.punteggi[:, :3], titoli_assi, valori, variabili, codici, nomi,
                percorsi["html_3d"], testi=profilo.testi_3d,
            )
            riepilogo["grafico_3d"] = {"assi": titoli_assi, "nota": profilo.nota_grafico_3d}
        else:
            riepilogo["percorsi"]["html_3d"] = None
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def stampa_esito(riepilogo: dict, cartella) -> None:
    """Riga finale della riga di comando, con l'avviso se manca un CSV delle fusioni."""
    print(
        f"Confronto completato (K = {riepilogo['k_minimo']}..{riepilogo['k_massimo']}, "
        f"{riepilogo['numero_alimenti_utilizzati']} alimenti). "
        f"ARI massimo {riepilogo['k_ari_massimo']['ari']:.3f} a K = {riepilogo['k_ari_massimo']['k']}; "
        f"AMI massimo {riepilogo['k_ami_massimo']['ami']:.3f} a K = {riepilogo['k_ami_massimo']['k']}. "
        f"Output in {cartella}"
    )
    for nome, esito in riepilogo["verifiche"].items():
        if esito == CSV_ASSENTE:
            print(f"ATTENZIONE: {nome} assente, confronto con le partizioni salvate non eseguito.")
