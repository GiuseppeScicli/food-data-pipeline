"""Imputazione per mediana di categoria e PCA sui valori non standardizzati.

Le scelte sono documentate in docs/analisi_macronutrienti/pca/02_metodo.md.

- Imputazione: un valore mancante è sostituito dalla mediana dei valori
  osservati dello stesso nutriente nella categoria dell'alimento.
- PCA: ``sklearn.decomposition.PCA`` sui dati centrati e non scalati, quindi
  sulla matrice di covarianza (con denominatore n − 1, come scikit-learn). Si
  calcolano tutte le componenti, quindi la somma delle varianze spiegate deve
  coincidere con la varianza totale: è verificato a ogni esecuzione.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA


TOLLERANZA_RELATIVA_VARIANZA = 1e-9
QUOTA_FRECCE = 0.8
QUOTA_VICINANZA = 0.03


class MedianaNonCalcolabileError(ValueError):
    """Una categoria con valori da imputare non ha nessun valore osservato."""


class ScomposizioneVarianzaPCAError(RuntimeError):
    """La somma delle varianze spiegate non coincide con la varianza totale."""


@dataclass
class RisultatoPCA:
    """Esito della PCA: una riga di ``punteggi`` per osservazione, una riga di ``componenti`` per PC."""

    punteggi: np.ndarray
    componenti: np.ndarray
    """Loadings: righe = componenti, colonne = variabili (vettori unitari)."""
    varianza_spiegata: np.ndarray
    rapporto_varianza_spiegata: np.ndarray
    media: np.ndarray
    varianza_totale: float
    scarto_scomposizione_varianza: float

    @property
    def rapporto_cumulato(self) -> np.ndarray:
        return np.cumsum(self.rapporto_varianza_spiegata)


def imputa_mediana_per_categoria(
    valori: pd.DataFrame, nutrienti, colonna_categoria="categoria",
) -> tuple[pd.DataFrame, dict, list[dict]]:
    """Sostituisce i NaN dei ``nutrienti`` con la mediana dei valori osservati della stessa categoria.

    Restituisce (tabella imputata, mediane, imputazioni):

    - mediane: ``{nutriente: {categoria: {"mediana", "numero_valori_osservati",
      "numero_valori_imputati"}}}``, solo per le categorie con valori imputati;
    - imputazioni: una voce per valore imputato (codice se presente, categoria,
      nutriente, valore imputato).

    Solleva MedianaNonCalcolabileError se una categoria con valori mancanti non
    ha nessun valore osservato del nutriente.
    """
    if isinstance(nutrienti, str):
        raise TypeError("nutrienti deve essere una sequenza di nomi, non una stringa.")
    nutrienti = list(nutrienti)
    mancanti = [c for c in [colonna_categoria, *nutrienti] if c not in valori.columns]
    if mancanti:
        raise KeyError("Colonne mancanti: " + ", ".join(mancanti))
    if valori[colonna_categoria].isna().any():
        raise ValueError("Ogni alimento deve avere una categoria.")

    risultato = valori.copy()
    mediane: dict[str, dict] = {}
    imputazioni: list[dict] = []
    for nutriente in nutrienti:
        colonna = pd.to_numeric(risultato[nutriente], errors="raise").astype(float)
        assenti = colonna.isna()
        if not assenti.any():
            continue
        mediane[nutriente] = {}
        for categoria in sorted(risultato.loc[assenti, colonna_categoria].unique()):
            nella_categoria = risultato[colonna_categoria] == categoria
            osservati = colonna[nella_categoria & ~assenti]
            if osservati.empty:
                raise MedianaNonCalcolabileError(
                    f"La categoria '{categoria}' non ha valori osservati di '{nutriente}': "
                    "impossibile calcolare la mediana."
                )
            mediana = float(osservati.median())
            da_riempire = nella_categoria & assenti
            colonna[da_riempire] = mediana
            mediane[nutriente][categoria] = {
                "mediana": mediana,
                "numero_valori_osservati": int(len(osservati)),
                "numero_valori_imputati": int(da_riempire.sum()),
            }
            for indice in risultato.index[da_riempire]:
                voce = {
                    colonna_id: risultato.at[indice, colonna_id]
                    for colonna_id in ("codice_alimento", "nome_alimento")
                    if colonna_id in risultato.columns
                }
                voce.update(categoria=categoria, nutriente=nutriente, valore_imputato=mediana)
                imputazioni.append(voce)
        risultato[nutriente] = colonna
    return risultato, mediane, imputazioni


def esegui_pca(valori) -> RisultatoPCA:
    """PCA con tutte le componenti, senza standardizzazione; verifica la scomposizione della varianza."""
    try:
        matrice = np.asarray(valori, dtype=float)
    except (TypeError, ValueError) as errore:
        raise ValueError("valori deve contenere dati numerici.") from errore
    if matrice.ndim != 2 or matrice.shape[1] < 2:
        raise ValueError("valori deve essere una matrice con almeno due variabili.")
    if matrice.shape[0] < 2:
        raise ValueError("Servono almeno due osservazioni per la PCA.")
    if not np.isfinite(matrice).all():
        raise ValueError("valori contiene dati non finiti (imputare prima i mancanti).")
    varianza_totale = float(matrice.var(axis=0, ddof=1).sum())
    if varianza_totale <= 0:
        raise ValueError("La varianza totale è nulla: tutte le osservazioni coincidono.")

    modello = PCA(n_components=min(matrice.shape), svd_solver="full")
    punteggi = modello.fit_transform(matrice)
    scarto = abs(float(modello.explained_variance_.sum()) - varianza_totale)
    if scarto > TOLLERANZA_RELATIVA_VARIANZA * max(varianza_totale, 1.0):
        raise ScomposizioneVarianzaPCAError(
            f"Somma delle varianze spiegate {modello.explained_variance_.sum()!r} "
            f"diversa dalla varianza totale {varianza_totale!r}."
        )
    return RisultatoPCA(
        punteggi=punteggi,
        componenti=modello.components_,
        varianza_spiegata=modello.explained_variance_,
        rapporto_varianza_spiegata=modello.explained_variance_ratio_,
        media=modello.mean_,
        varianza_totale=varianza_totale,
        scarto_scomposizione_varianza=scarto,
    )


def fattore_scala_frecce(punteggi, componenti, assi=(0, 1), quota=QUOTA_FRECCE) -> float:
    """Fattore che porta la freccia più lunga a ``quota`` del punteggio più lontano dall'origine.

    Le frecce del biplot sono ``loading × fattore``: lo stesso fattore per tutte
    le variabili e per i due assi, così lunghezze e angoli restano confrontabili.
    """
    if not 0 < quota <= 1:
        raise ValueError("quota deve essere in (0, 1].")
    assi = list(assi)
    piano_punteggi = np.asarray(punteggi, dtype=float)[:, assi]
    piano_frecce = np.asarray(componenti, dtype=float)[assi, :].T
    raggio_punteggi = float(np.linalg.norm(piano_punteggi, axis=1).max())
    raggio_frecce = float(np.linalg.norm(piano_frecce, axis=1).max())
    if raggio_frecce == 0 or raggio_punteggi == 0:
        raise ValueError("Punteggi o loadings nulli nel piano scelto.")
    return quota * raggio_punteggi / raggio_frecce


def gruppi_estremi(punteggi, numero, assi=(0, 1), quota_vicinanza=QUOTA_VICINANZA) -> list[list[int]]:
    """I ``numero`` gruppi di punti più lontani dall'origine nel piano ``assi``.

    Si scorrono le osservazioni dalla più lontana dall'origine: un'osservazione
    entra nel primo gruppo il cui capofila (la sua osservazione più lontana)
    dista al più ``quota_vicinanza`` × la distanza massima dall'origine,
    altrimenti apre un nuovo gruppo. Così alimenti con composizione identica o
    quasi (per esempio gli oli) ricevono un'etichetta sola invece di etichette
    sovrapposte. Ogni gruppo inizia dal capofila; i gruppi sono in ordine di
    distanza decrescente.
    """
    if numero < 0:
        raise ValueError("numero deve essere non negativo.")
    if quota_vicinanza < 0:
        raise ValueError("quota_vicinanza deve essere non negativa.")
    piano = np.asarray(punteggi, dtype=float)[:, list(assi)]
    distanze = np.linalg.norm(piano, axis=1)
    raggio = quota_vicinanza * float(distanze.max()) if len(distanze) else 0.0
    gruppi: list[list[int]] = []
    for indice in np.argsort(-distanze, kind="stable"):
        indice = int(indice)
        for gruppo in gruppi:
            if np.linalg.norm(piano[indice] - piano[gruppo[0]]) <= raggio:
                gruppo.append(indice)
                break
        else:
            if len(gruppi) == numero:
                continue
            gruppi.append([indice])
    return gruppi
