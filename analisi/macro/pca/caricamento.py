"""Lettura in sola lettura dei macronutrienti per la PCA.

Riusa query, conversione dei valori e costanti del caricamento del clustering
gerarchico (``analisi.macro.clustering.gerarchico.caricamento``), senza
modificarlo. Regole (motivate in docs/analisi_macronutrienti/pca/01_obiettivo_e_dati.md):

- si usano tutti gli alimenti non cotti (``cottura_alimento.stato_cottura = false``),
  bevande alcoliche comprese; se un alimento non ha la riga di cottura
  l'esecuzione si blocca;
- i valori sono quelli per 100 g di parte edibile; le tracce valgono ``VALORE_TRACCE``;
- per i nutrienti in ``NUTRIENTI_IMPUTABILI`` un valore assente (riga mancante o
  riga senza valore né tracce) non esclude l'alimento: resta ``NaN`` ed è
  registrato tra i valori da imputare;
- ogni altro problema (valore assente di un nutriente non imputabile, valore
  negativo o non finito) esclude l'alimento ed è registrato con il motivo.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from analisi.macro.clustering.gerarchico.caricamento import (
    DESCRIZIONE_MOTIVI,
    MOTIVO_RIGA_ASSENTE,
    MOTIVO_VALORE_MANCANTE,
    VALORE_TRACCE,
    DatiNonCoerentiError,
    _converti,
    _leggi,
)


NUTRIENTI_PCA = (
    "Proteine (g)",
    "Lipidi (g)",
    "Carboidrati disponibili (g)",
    "Alcool (g)",
    "Fibra totale (g)",
)
NUTRIENTI_IMPUTABILI = ("Fibra totale (g)",)
MOTIVI_IMPUTABILI = frozenset({MOTIVO_RIGA_ASSENTE, MOTIVO_VALORE_MANCANTE})

__all__ = [
    "DESCRIZIONE_MOTIVI",
    "NUTRIENTI_IMPUTABILI",
    "NUTRIENTI_PCA",
    "VALORE_TRACCE",
    "DatiNonCoerentiError",
    "DatiPCA",
    "carica_dati_pca",
]


@dataclass
class DatiPCA:
    """Matrice alimenti × nutrienti per la PCA, con i valori ancora da imputare."""

    valori: pd.DataFrame
    """Colonne ``codice_alimento``, ``nome_alimento``, ``categoria`` e una per nutriente (NaN = da imputare)."""
    da_imputare: list[dict] = field(default_factory=list)
    """Una voce per valore assente di un nutriente imputabile: codice, nome, categoria, nutriente, motivo."""
    esclusi: list[dict] = field(default_factory=list)
    """Una voce per valore problematico che esclude l'alimento: codice, nome, nutriente, motivo, valore."""
    numero_alimenti_anagrafica: int = 0
    numero_alimenti_cotti: int = 0
    numero_tracce: dict[str, int] = field(default_factory=dict)

    @property
    def codici_esclusi(self) -> list[str]:
        return sorted({voce["codice_alimento"] for voce in self.esclusi})

    @property
    def nutrienti(self) -> list[str]:
        return [
            c for c in self.valori.columns
            if c not in ("codice_alimento", "nome_alimento", "categoria")
        ]


def carica_dati_pca(
    motore=None, nutrienti=NUTRIENTI_PCA, nutrienti_imputabili=NUTRIENTI_IMPUTABILI,
) -> DatiPCA:
    """Legge i nutrienti di tutti gli alimenti non cotti, lasciando NaN i valori imputabili mancanti."""
    if motore is None:
        from app.core.database import engine as motore

    nutrienti = tuple(nutrienti)
    if not nutrienti or len(set(nutrienti)) != len(nutrienti):
        raise ValueError("nutrienti deve contenere nomi non duplicati.")
    if isinstance(nutrienti_imputabili, str):
        raise TypeError("nutrienti_imputabili deve essere una sequenza di nomi, non una stringa.")
    nutrienti_imputabili = tuple(nutrienti_imputabili)
    estranei = [n for n in nutrienti_imputabili if n not in nutrienti]
    if estranei:
        raise ValueError("Nutrienti imputabili non tra le variabili: " + ", ".join(estranei))

    presenti, alimenti, righe_valori = _leggi(motore, nutrienti)

    assenti = [nome for nome in nutrienti if nome not in presenti]
    if assenti:
        raise DatiNonCoerentiError(
            "Macronutrienti assenti dalla tabella macronutriente: " + ", ".join(assenti)
        )

    senza_cottura = sorted(codice for codice, _, _, stato in alimenti if stato is None)
    if senza_cottura:
        raise DatiNonCoerentiError(
            f"{len(senza_cottura)} alimenti senza riga in cottura_alimento: "
            + ", ".join(senza_cottura[:20])
            + (" ..." if len(senza_cottura) > 20 else "")
        )

    anagrafica = {codice: (nome, categoria) for codice, nome, categoria, _ in alimenti}
    non_cotti = sorted(codice for codice, _, _, stato in alimenti if not stato)

    per_alimento: dict[str, dict[str, tuple]] = {}
    for codice, nutriente, valore, valore_testuale in righe_valori:
        righe = per_alimento.setdefault(codice, {})
        if nutriente in righe:
            raise DatiNonCoerentiError(
                f"Più righe del nutriente '{nutriente}' per l'alimento {codice}."
            )
        righe[nutriente] = (valore, valore_testuale)

    righe_matrice = []
    da_imputare = []
    esclusi = []
    tracce = dict.fromkeys(nutrienti, 0)
    for codice in non_cotti:
        nome, categoria = anagrafica[codice]
        riga = {"codice_alimento": codice, "nome_alimento": nome, "categoria": categoria}
        problemi = []
        mancanti_imputabili = []
        tracce_alimento = []
        for nutriente in nutrienti:
            if nutriente not in per_alimento.get(codice, {}):
                numero, motivo, traccia, originale = None, MOTIVO_RIGA_ASSENTE, False, None
            else:
                valore, valore_testuale = per_alimento[codice][nutriente]
                numero, motivo, traccia = _converti(valore, valore_testuale)
                originale = valore if valore is not None else valore_testuale
                originale = None if originale is None else str(originale)
            if motivo is None:
                riga[nutriente] = numero
                if traccia:
                    tracce_alimento.append(nutriente)
            elif nutriente in nutrienti_imputabili and motivo in MOTIVI_IMPUTABILI:
                riga[nutriente] = np.nan
                mancanti_imputabili.append((nutriente, motivo))
            else:
                problemi.append((nutriente, motivo, originale))
        if problemi:
            esclusi.extend(
                {
                    "codice_alimento": codice,
                    "nome_alimento": nome,
                    "nutriente": nutriente,
                    "motivo": motivo,
                    "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
                    "valore_originale": originale,
                }
                for nutriente, motivo, originale in problemi
            )
            continue
        da_imputare.extend(
            {
                "codice_alimento": codice,
                "nome_alimento": nome,
                "categoria": categoria,
                "nutriente": nutriente,
                "motivo": motivo,
            }
            for nutriente, motivo in mancanti_imputabili
        )
        for nutriente in tracce_alimento:
            tracce[nutriente] += 1
        righe_matrice.append(riga)

    colonne = ["codice_alimento", "nome_alimento", "categoria", *nutrienti]
    matrice = pd.DataFrame(righe_matrice, columns=colonne)
    matrice[list(nutrienti)] = matrice[list(nutrienti)].astype(float)
    return DatiPCA(
        valori=matrice,
        da_imputare=da_imputare,
        esclusi=esclusi,
        numero_alimenti_anagrafica=len(alimenti),
        numero_alimenti_cotti=len(alimenti) - len(non_cotti),
        numero_tracce=tracce,
    )
