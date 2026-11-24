"""Accesso al modello di embedding locale tramite Ollama.

Il resto del modulo dipende solo dall'interfaccia ``ClientEmbedding``: i test
usano un client finto, senza Ollama né rete.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol


MODELLO_PREDEFINITO = "qwen3-embedding:4b"
HOST_PREDEFINITO = "http://localhost:11434"


class OllamaError(RuntimeError):
    """Errore nella comunicazione con Ollama o nella risposta del modello."""


class ClientEmbedding(Protocol):
    modello: str

    def digest(self) -> str:
        """Digest della versione installata del modello."""

    def embed(self, testi: Sequence[str]) -> list[list[float]]:
        """Un vettore per testo, nello stesso ordine."""


def _nome_completo(modello: str) -> str:
    return modello if ":" in modello else f"{modello}:latest"


class ClientOllama:
    """Client minimo verso il server Ollama locale."""

    def __init__(self, modello: str = MODELLO_PREDEFINITO, host: str = HOST_PREDEFINITO):
        try:
            import ollama
        except ImportError as errore:
            raise OllamaError(
                "Il pacchetto Python 'ollama' non è installato: pip install ollama"
            ) from errore
        self._ollama = ollama
        self._client = ollama.Client(host=host)
        self.modello = modello
        self.host = host

    def _chiama(self, funzione, *argomenti, **opzioni):
        try:
            return funzione(*argomenti, **opzioni)
        except ConnectionError as errore:
            raise OllamaError(
                f"Ollama non risponde su {self.host}: avviare l'applicazione Ollama "
                "oppure 'ollama serve'."
            ) from errore
        except self._ollama.ResponseError as errore:
            if errore.status_code == 404:
                raise OllamaError(
                    f"Modello '{self.modello}' non installato: ollama pull {self.modello}"
                ) from errore
            raise OllamaError(f"Errore di Ollama ({errore.status_code}): {errore.error}") from errore

    def digest(self) -> str:
        cercato = _nome_completo(self.modello)
        elenco = self._chiama(self._client.list)
        for voce in elenco.models:
            if voce.model == cercato:
                return voce.digest
        raise OllamaError(f"Modello '{self.modello}' non installato: ollama pull {self.modello}")

    def embed(self, testi: Sequence[str]) -> list[list[float]]:
        # truncate=False: un testo più lungo del contesto deve fallire, non essere tagliato.
        risposta = self._chiama(
            self._client.embed, model=self.modello, input=list(testi), truncate=False,
        )
        vettori = [list(v) for v in risposta.embeddings]
        if len(vettori) != len(testi):
            raise OllamaError(
                f"Ollama ha restituito {len(vettori)} embedding per {len(testi)} testi."
            )
        return vettori
