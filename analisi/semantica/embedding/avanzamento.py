"""Riga di avanzamento nel terminale, senza dipendenze esterne.

In un terminale interattivo la riga si aggiorna sul posto; se l'output è
reindirizzato su file viene scritta una riga per aggiornamento.
"""

from __future__ import annotations

import sys
import time


def _secondi(valore: float) -> str:
    valore = int(round(valore))
    if valore < 60:
        return f"{valore} s"
    minuti, secondi = divmod(valore, 60)
    return f"{minuti} min {secondi:02d} s"


def formatta_avanzamento(fatti: int, totale: int, trascorsi: float) -> str:
    """Es. ``Embedding chiavi: 160/464 (34,5%) | mancano 304 | trascorsi 12 s | stima residua ~23 s``."""
    percentuale = 100 * fatti / totale if totale else 100.0
    parti = [
        f"Embedding chiavi: {fatti}/{totale} ({percentuale:.1f}%)".replace(".", ","),
        f"mancano {totale - fatti}",
        f"trascorsi {_secondi(trascorsi)}",
    ]
    if 0 < fatti < totale:
        parti.append(f"stima residua ~{_secondi(trascorsi / fatti * (totale - fatti))}")
    return " | ".join(parti)


class Avanzamento:
    def __init__(self, totale: int, flusso=None, orologio=time.monotonic):
        self.totale = totale
        self.flusso = flusso if flusso is not None else sys.stdout
        self.orologio = orologio
        self.inizio = orologio()
        self.fatti = 0
        self.interattivo = bool(getattr(self.flusso, "isatty", lambda: False)())
        self._lunghezza = 0

    def _scrivi(self, riga: str) -> None:
        if self.interattivo:
            spazi = " " * max(0, self._lunghezza - len(riga))
            self.flusso.write("\r" + riga + spazi)
            self._lunghezza = len(riga)
        else:
            self.flusso.write(riga + "\n")
        self.flusso.flush()

    def avvia(self) -> None:
        self._scrivi(formatta_avanzamento(0, self.totale, 0.0))

    def aggiorna(self, aggiunti: int) -> None:
        self.fatti += aggiunti
        self._scrivi(formatta_avanzamento(self.fatti, self.totale, self.orologio() - self.inizio))

    def chiudi(self) -> None:
        if self.interattivo:
            self.flusso.write("\n")
            self.flusso.flush()

    @property
    def trascorsi(self) -> float:
        return self.orologio() - self.inizio
