"""Excel di sola visualizzazione dei cluster di chiavi abbinati tra k-means e gerarchico.

Il file è generato da ``confronto`` e sovrascritto a ogni esecuzione: non va
modificato a mano. Ha la struttura dell'Excel degli abbinamenti dei
macronutrienti, con le chiavi al posto degli alimenti. Al posto dei centroidi
(2560 dimensioni senza significato proprio) riporta la similarità coseno tra i
centroidi dei due cluster e la chiave rappresentativa di ciascuno. Fogli:

- "Riepilogo abbinamenti": una riga per coppia abbinata (assegnazione ungherese);
- "K=2" … "K=65": un blocco per coppia, k-means a sinistra e gerarchico a destra:
  prima le chiavi in comune (stessa chiave sulla stessa riga), poi quelle solo
  k-means e solo gerarchico.
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import SOGLIA_JACCARD_DEBOLE
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_abbinamenti import (
    RIEMPIMENTO_DEBOLE,
    TESTO_DEBOLE,
    _cella_stato,
)
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.stati import (
    CHIAVI_INDICI,
    IN_COMUNE,
    SOLO_GERARCHICO,
    SOLO_KMEANS,
)
from analisi.macro.clustering.gerarchico.excel_cluster import FONT_TITOLO, _cella_cluster, _intestazione, _larghezze
from analisi.semantica.clustering_gerarchico.calcolo import indicatori_cluster
from analisi.semantica.confronto_kmeans_vs_gerarchico.calcolo import similarita_centroidi


NOME_FILE = "abbinamenti_cluster_K{k_min}_K{k_max}.xlsx"
NOTA_FILE = "File generato dal codice: non modificare a mano."
COLONNA_GERARCHICO = 7  # G: inizio del lato gerarchico (A stato, B–E k-means, F vuota)


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / NOME_FILE.format(k_min=k_min, k_max=k_max)


def _rappresentante(indici, dati):
    return indicatori_cluster(dati.vettori[indici], [dati.chiavi["nome"].iloc[i] for i in indici])["rappresentante"]


def _foglio_riepilogo(libro, abbinamenti, dati, metodo):
    foglio = libro.active
    foglio.title = "Riepilogo abbinamenti"
    foglio["A1"] = f"Cluster di chiavi abbinati tra k-means e gerarchico ({metodo})"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "Abbinamento uno a uno dei cluster che massimizza le chiavi in comune "
        "(assegnazione ungherese). Jaccard = in comune / unione dei due cluster; "
        f"abbinamento debole se Jaccard < {str(SOGLIA_JACCARD_DEBOLE).replace('.', ',')} "
        "(righe rosate). Similarità tra i centroidi: coseno tra le medie dei due cluster. "
        f"{NOTA_FILE}"
    )
    titoli = [
        "K", "Cluster k-means", "Cluster gerarchico", "Chiavi k-means", "Chiavi gerarchico",
        "In comune", "Solo k-means", "Solo gerarchico", "Jaccard", "Debole",
        "Similarità coseno tra i centroidi", "Rappresentante k-means", "Rappresentante gerarchico",
    ]
    _intestazione(foglio, 4, 1, titoli)
    riga = 5
    for k in sorted(abbinamenti):
        for coppia in abbinamenti[k]:
            foglio.cell(riga, 1, k)
            _cella_cluster(foglio.cell(riga, 2), coppia["cluster_kmeans"])
            _cella_cluster(foglio.cell(riga, 3), coppia["cluster_gerarchico"])
            valori = [
                coppia["numerosita_kmeans"], coppia["numerosita_gerarchico"], coppia["in_comune"],
                len(coppia["indici_solo_kmeans"]), len(coppia["indici_solo_gerarchico"]),
            ]
            for colonna, valore in enumerate(valori, start=4):
                foglio.cell(riga, colonna, valore)
            foglio.cell(riga, 9, coppia["jaccard"]).number_format = "0.000"
            foglio.cell(riga, 10, TESTO_DEBOLE if coppia["debole"] else "")
            foglio.cell(riga, 11, similarita_centroidi(
                coppia["centroide_kmeans"], coppia["centroide_gerarchico"],
            )).number_format = "0.000"
            membri_km = sorted(coppia["indici_comuni"] + coppia["indici_solo_kmeans"])
            membri_ge = sorted(coppia["indici_comuni"] + coppia["indici_solo_gerarchico"])
            foglio.cell(riga, 12, _rappresentante(membri_km, dati))
            foglio.cell(riga, 13, _rappresentante(membri_ge, dati))
            if coppia["debole"]:
                for colonna in [1, *range(4, 14)]:
                    foglio.cell(riga, colonna).fill = RIEMPIMENTO_DEBOLE
            riga += 1
    foglio.freeze_panes = "D5"
    larghezze = {"A": 6, "B": 10, "C": 12, "D": 10, "E": 12, "F": 10, "G": 12, "H": 14, "I": 9, "J": 8,
                 "K": 16, "L": 30, "M": 30}
    _larghezze(foglio, larghezze)


def _scrivi_chiave(foglio, riga, colonna, numero_cluster, indice, dati):
    _cella_cluster(foglio.cell(riga, colonna), numero_cluster)
    foglio.cell(riga, colonna + 1, int(dati.chiavi["id_chiave"].iloc[indice]))
    foglio.cell(riga, colonna + 2, dati.chiavi["nome"].iloc[indice])
    foglio.cell(riga, colonna + 3, int(dati.chiavi["numero_alimenti"].iloc[indice]))


def _foglio_k(libro, k, coppie, dati):
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Coppie abbinate con K = {k}: k-means a sinistra, gerarchico a destra"
    foglio["A1"].font = FONT_TITOLO
    deboli = sum(c["debole"] for c in coppie)
    foglio["A2"] = (
        f"{len(coppie)} coppie, {deboli} deboli. In ogni blocco prima le chiavi in comune "
        "(stessa chiave sulla stessa riga), poi quelle solo k-means e solo gerarchico, "
        f"in ordine di nome. {NOTA_FILE}"
    )
    nomi = dati.chiavi["nome"].tolist()
    ordine = lambda indici: sorted(indici, key=lambda i: (nomi[i], i))  # noqa: E731
    riga = 4
    for coppia in coppie:
        km, ge = coppia["cluster_kmeans"], coppia["cluster_gerarchico"]
        titolo = (
            f"Cluster k-means {km} ({coppia['numerosita_kmeans']} chiavi) ↔ cluster gerarchico "
            f"{ge} ({coppia['numerosita_gerarchico']}): {coppia['in_comune']} in comune, "
            f"Jaccard {coppia['jaccard']:.3f}".replace(".", ",")
            + (" — abbinamento debole" if coppia["debole"] else "")
        )
        cella = foglio.cell(riga, 1, titolo)
        cella.font = Font(bold=True, size=12, color="B00020" if coppia["debole"] else "000000")
        riga += 1
        colonne_lato = ["Cluster", "Id chiave", "Chiave", "Alimenti"]
        _intestazione(foglio, riga, 1, ["Stato"])
        _intestazione(foglio, riga, 2, [f"K-means: {c}" if i == 0 else c for i, c in enumerate(colonne_lato)])
        _intestazione(foglio, riga, COLONNA_GERARCHICO,
                      [f"Gerarchico: {c}" if i == 0 else c for i, c in enumerate(colonne_lato)])
        riga += 1
        for stato in (IN_COMUNE, SOLO_KMEANS, SOLO_GERARCHICO):
            for indice in ordine(coppia[CHIAVI_INDICI[stato]]):
                _cella_stato(foglio.cell(riga, 1), stato)
                if stato != SOLO_GERARCHICO:
                    _scrivi_chiave(foglio, riga, 2, km, indice, dati)
                if stato != SOLO_KMEANS:
                    _scrivi_chiave(foglio, riga, COLONNA_GERARCHICO, ge, indice, dati)
                riga += 1
        riga += 1
    larghezze = {"A": 16, get_column_letter(COLONNA_GERARCHICO - 1): 3}
    for inizio in (2, COLONNA_GERARCHICO):
        larghezze[get_column_letter(inizio)] = 18
        larghezze[get_column_letter(inizio + 1)] = 10
        larghezze[get_column_letter(inizio + 2)] = 34
        larghezze[get_column_letter(inizio + 3)] = 10
    _larghezze(foglio, larghezze)


def scrivi_excel_abbinamenti(abbinamenti: dict, dati, percorso, *, metodo) -> int:
    """Scrive il riepilogo e un foglio per K; restituisce il numero di fogli.

    ``abbinamenti`` è il risultato di ``abbinamenti_per_k`` calcolato sulle
    chiavi di ``dati`` (``DatiEmbeddingChiavi``) nello stesso ordine.
    """
    if not abbinamenti:
        raise ValueError("Nessun abbinamento da scrivere.")
    libro = Workbook()
    _foglio_riepilogo(libro, abbinamenti, dati, metodo)
    for k in sorted(abbinamenti):
        _foglio_k(libro, k, abbinamenti[k], dati)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)
