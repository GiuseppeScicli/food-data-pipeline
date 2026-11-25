"""Lettura in sola lettura degli aminoacidi essenziali, condivisa da PCA e clustering gerarchico.

Riusa la conversione dei valori (``_converti``), il valore delle tracce, i codici
dei motivi di esclusione e l'eccezione del caricamento dei macronutrienti
(``analisi.macro.clustering.gerarchico.caricamento``), senza modificarlo; le
query sono proprie perché leggono le tabelle degli aminoacidi. Regole (motivate
in docs/analisi_aminoacidi/pca/01_obiettivo_e_dati.md):

- si usano gli alimenti non cotti (``cottura_alimento.stato_cottura = false``);
  se un alimento non ha la riga di cottura l'esecuzione si blocca;
- si escludono gli alimenti delle categorie in ``CATEGORIE_ESCLUSE`` (le
  bevande alcoliche: proteine in tracce, quindi profilo per 100 g di proteine
  non definito); se una categoria indicata non esiste nell'anagrafica
  l'esecuzione si blocca. Gli esclusi per categoria sono contati a parte, non
  sono errori di dati;
- le variabili sono nove (``VARIABILI``): sette aminoacidi singoli e due somme,
  Metionina + Cistina e Fenilalanina + Tirosina, costruite dalle undici
  componenti in ``COMPONENTI``;
- i valori sono quelli per 100 g di proteine come pubblicati dal CREA; le
  tracce (``valore_testuale = 'tr'``) valgono ``VALORE_TRACCE`` come nell'analisi
  dei macronutrienti, anche dentro le somme (prima si sostituisce, poi si somma);
- le tracce sono contate per componente (``numero_tracce``) e per variabile
  (``numero_tracce_variabili``): un alimento conta per una variabile somma se
  almeno una delle sue componenti è in tracce, perché il valore contiene 0,0001;
- nessuna imputazione: un alimento senza corpoaminoacidi, o a cui manca anche
  una sola componente (riga assente o riga senza valore né tracce), è escluso;
  lo stesso per un valore negativo o non finito. Ogni esclusione è registrata
  con il motivo.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd
import sqlalchemy as sa

from analisi.macro.clustering.gerarchico.caricamento import (
    MOTIVO_RIGA_ASSENTE,
    MOTIVO_VALORE_MANCANTE,
    MOTIVO_VALORE_NEGATIVO,
    MOTIVO_VALORE_NON_FINITO,
    VALORE_TRACCE,
    DatiNonCoerentiError,
    _converti,
)


VARIABILI = {
    "Istidina": ("Istidina",),
    "Isoleucina": ("Isoleucina",),
    "Leucina": ("Leucina",),
    "Lisina": ("Lisina",),
    "Treonina": ("Treonina",),
    "Triptofano": ("Triptofano",),
    "Valina": ("Valina",),
    "Metionina + Cistina": ("Metionina", "Cistina"),
    "Fenilalanina + Tirosina": ("Fenilalanina", "Tirosina"),
}
"""Variabile dell'analisi → aminoacidi del database che la compongono (sommati)."""

COMPONENTI = tuple(c for componenti in VARIABILI.values() for c in componenti)

CATEGORIE_ESCLUSE = ("Bevande alcoliche",)
"""Categorie escluse per scelta: le proteine sono in tracce e il profilo per 100 g di proteine non è definito."""

UNITA = "g per 100 g di proteine"

MOTIVO_CORPO_ASSENTE = "corpoaminoacidi_assente"

DESCRIZIONE_MOTIVI = {
    MOTIVO_CORPO_ASSENTE: "L'alimento non ha la riga in corpoaminoacidi: nessun aminoacido nel database.",
    MOTIVO_RIGA_ASSENTE: "Nel database non esiste la riga dell'aminoacido per l'alimento.",
    MOTIVO_VALORE_MANCANTE: "La riga esiste ma non contiene un valore numerico né tracce.",
    MOTIVO_VALORE_NON_FINITO: "Il valore numerico non è finito.",
    MOTIVO_VALORE_NEGATIVO: "Il valore è negativo, impossibile per un contenuto.",
}

QUERY_AMINOACIDI = sa.text(
    "SELECT nome_aminoacido FROM aminoacido WHERE nome_aminoacido IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

QUERY_ALIMENTI = sa.text(
    "SELECT a.codice_alimento, a.nome_alimento, a.categoria, k.stato_cottura "
    "FROM anagrafica_alimenti a "
    "LEFT JOIN cottura_alimento k ON k.codice_alimento = a.codice_alimento"
)

QUERY_CORPI = sa.text("SELECT codice_alimento FROM corpoaminoacidi")

QUERY_VALORI = sa.text(
    "SELECT c.codice_alimento, m.nome_aminoacido, v.valore, v.valore_testuale "
    "FROM valore_aminoacido v "
    "JOIN corpoaminoacidi c ON c.id = v.id_corpoaminoacidi "
    "JOIN aminoacido m ON m.id = v.id_aminoacido "
    "WHERE m.nome_aminoacido IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

COLONNE_ANAGRAFICA = ("codice_alimento", "nome_alimento", "categoria")

__all__ = [
    "CATEGORIE_ESCLUSE",
    "COMPONENTI",
    "DESCRIZIONE_MOTIVI",
    "MOTIVO_CORPO_ASSENTE",
    "UNITA",
    "VALORE_TRACCE",
    "VARIABILI",
    "DatiAminoacidi",
    "DatiNonCoerentiError",
    "carica_aminoacidi",
]


@dataclass
class DatiAminoacidi:
    """Matrice alimenti × variabili degli aminoacidi, senza valori mancanti."""

    valori: pd.DataFrame
    """Colonne ``codice_alimento``, ``nome_alimento``, ``categoria`` e una per variabile."""
    esclusi: list[dict] = field(default_factory=list)
    """Una voce per valore problematico che esclude l'alimento: codice, nome, categoria, aminoacido, motivo, valore."""
    numero_alimenti_anagrafica: int = 0
    numero_alimenti_cotti: int = 0
    numero_tracce: dict[str, int] = field(default_factory=dict)
    """Per componente (aminoacido del database), quanti alimenti utilizzati hanno tracce."""
    numero_tracce_variabili: dict[str, int] = field(default_factory=dict)
    """Per variabile dell'analisi, quanti alimenti utilizzati hanno almeno una componente in tracce."""
    codici_solo_tracce: list[str] = field(default_factory=list)
    """Alimenti utilizzati con tutte le componenti in tracce (profilo costante)."""
    esclusi_per_categoria: dict[str, int] = field(default_factory=dict)
    """Alimenti non cotti esclusi per scelta di categoria (non sono errori di dati)."""

    @property
    def codici_esclusi(self) -> list[str]:
        return sorted({voce["codice_alimento"] for voce in self.esclusi})

    @property
    def variabili(self) -> list[str]:
        return [c for c in self.valori.columns if c not in COLONNE_ANAGRAFICA]


def _leggi(motore, componenti):
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        presenti = set(connessione.execute(QUERY_AMINOACIDI, {"nomi": list(componenti)}).scalars())
        alimenti = connessione.execute(QUERY_ALIMENTI).all()
        con_corpo = set(connessione.execute(QUERY_CORPI).scalars())
        valori = connessione.execute(QUERY_VALORI, {"nomi": list(componenti)}).all()
        connessione.rollback()
    return presenti, alimenti, con_corpo, valori


def _verifica_variabili(variabili) -> dict[str, tuple[str, ...]]:
    if not isinstance(variabili, dict) or not variabili:
        raise ValueError("variabili deve essere un dizionario non vuoto nome → componenti.")
    normalizzate = {}
    for nome, componenti in variabili.items():
        if isinstance(componenti, str):
            raise TypeError(f"Le componenti di '{nome}' devono essere una sequenza, non una stringa.")
        componenti = tuple(componenti)
        if not componenti or len(set(componenti)) != len(componenti):
            raise ValueError(f"Le componenti di '{nome}' devono essere non vuote e non duplicate.")
        normalizzate[nome] = componenti
    tutte = [c for componenti in normalizzate.values() for c in componenti]
    if len(set(tutte)) != len(tutte):
        raise ValueError("Una componente non può comparire in più variabili.")
    return normalizzate


def carica_aminoacidi(
    motore=None, variabili=VARIABILI, categorie_escluse=CATEGORIE_ESCLUSE,
) -> DatiAminoacidi:
    """Legge le componenti degli alimenti non cotti e non esclusi per categoria; esclude chi ne ha anche una mancante."""
    if motore is None:
        from app.core.database import engine as motore

    variabili = _verifica_variabili(variabili)
    if isinstance(categorie_escluse, str):
        raise TypeError("categorie_escluse deve essere una sequenza di nomi, non una stringa.")
    categorie_escluse = tuple(categorie_escluse)
    componenti = tuple(c for gruppo in variabili.values() for c in gruppo)

    presenti, alimenti, con_corpo, righe_valori = _leggi(motore, componenti)

    assenti = [nome for nome in componenti if nome not in presenti]
    if assenti:
        raise DatiNonCoerentiError("Aminoacidi assenti dalla tabella aminoacido: " + ", ".join(assenti))

    senza_cottura = sorted(codice for codice, _, _, stato in alimenti if stato is None)
    if senza_cottura:
        raise DatiNonCoerentiError(
            f"{len(senza_cottura)} alimenti senza riga in cottura_alimento: "
            + ", ".join(senza_cottura[:20])
            + (" ..." if len(senza_cottura) > 20 else "")
        )

    categorie_presenti = {categoria for _, _, categoria, _ in alimenti}
    categorie_inesistenti = [c for c in categorie_escluse if c not in categorie_presenti]
    if categorie_inesistenti:
        raise DatiNonCoerentiError(
            "Categorie da escludere assenti dall'anagrafica: " + ", ".join(categorie_inesistenti)
        )

    anagrafica = {codice: (nome, categoria) for codice, nome, categoria, _ in alimenti}
    non_cotti = sorted(codice for codice, _, _, stato in alimenti if not stato)
    esclusi_per_categoria = {
        categoria: sum(1 for codice in non_cotti if anagrafica[codice][1] == categoria)
        for categoria in categorie_escluse
    }
    selezionati = [codice for codice in non_cotti if anagrafica[codice][1] not in categorie_escluse]

    per_alimento: dict[str, dict[str, tuple]] = {}
    for codice, aminoacido, valore, valore_testuale in righe_valori:
        righe = per_alimento.setdefault(codice, {})
        if aminoacido in righe:
            raise DatiNonCoerentiError(
                f"Più righe dell'aminoacido '{aminoacido}' per l'alimento {codice}."
            )
        righe[aminoacido] = (valore, valore_testuale)

    righe_matrice = []
    esclusi = []
    tracce = dict.fromkeys(componenti, 0)
    tracce_variabili = dict.fromkeys(variabili, 0)
    solo_tracce = []
    for codice in selezionati:
        nome, categoria = anagrafica[codice]
        voce_base = {"codice_alimento": codice, "nome_alimento": nome, "categoria": categoria}
        if codice not in con_corpo:
            esclusi.append({
                **voce_base, "aminoacido": None, "motivo": MOTIVO_CORPO_ASSENTE,
                "descrizione_motivo": DESCRIZIONE_MOTIVI[MOTIVO_CORPO_ASSENTE],
                "valore_originale": None,
            })
            continue
        numeri = {}
        problemi = []
        tracce_alimento = []
        for componente in componenti:
            if componente not in per_alimento.get(codice, {}):
                problemi.append((componente, MOTIVO_RIGA_ASSENTE, None))
                continue
            valore, valore_testuale = per_alimento[codice][componente]
            numero, motivo, traccia = _converti(valore, valore_testuale)
            if motivo is not None:
                originale = valore if valore is not None else valore_testuale
                problemi.append((componente, motivo, None if originale is None else str(originale)))
                continue
            numeri[componente] = numero
            if traccia:
                tracce_alimento.append(componente)
        if problemi:
            esclusi.extend(
                {
                    **voce_base,
                    "aminoacido": componente,
                    "motivo": motivo,
                    "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
                    "valore_originale": originale,
                }
                for componente, motivo, originale in problemi
            )
            continue
        for componente in tracce_alimento:
            tracce[componente] += 1
        for variabile, gruppo in variabili.items():
            if any(c in tracce_alimento for c in gruppo):
                tracce_variabili[variabile] += 1
        if len(tracce_alimento) == len(componenti):
            solo_tracce.append(codice)
        riga = dict(voce_base)
        for variabile, gruppo in variabili.items():
            riga[variabile] = sum(numeri[c] for c in gruppo)
        righe_matrice.append(riga)

    colonne = [*COLONNE_ANAGRAFICA, *variabili]
    matrice = pd.DataFrame(righe_matrice, columns=colonne)
    matrice[list(variabili)] = matrice[list(variabili)].astype(float)
    return DatiAminoacidi(
        valori=matrice,
        esclusi=esclusi,
        numero_alimenti_anagrafica=len(alimenti),
        numero_alimenti_cotti=len(alimenti) - len(non_cotti),
        numero_tracce=tracce,
        numero_tracce_variabili=tracce_variabili,
        codici_solo_tracce=solo_tracce,
        esclusi_per_categoria=esclusi_per_categoria,
    )
