"""Traduzione degli errori di Ollama, con ``ollama.Client`` sostituito: nessun server reale."""

from types import SimpleNamespace

import ollama
import pytest

from analisi.semantica.embedding.client import ClientOllama, OllamaError


pytestmark = [pytest.mark.unit]


class ClientSostituto:
    def __init__(self, host=None):
        self.host = host
        self.errore = None
        self.vettori = [[0.1, 0.2]]

    def list(self):
        if self.errore:
            raise self.errore
        return SimpleNamespace(models=[SimpleNamespace(model="qwen3-embedding:4b", digest="abc")])

    def embed(self, model, input, truncate):
        assert truncate is False
        if self.errore:
            raise self.errore
        return SimpleNamespace(embeddings=self.vettori)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(ollama, "Client", ClientSostituto)
    return ClientOllama("qwen3-embedding:4b")


def test_digest_del_modello_installato(client):
    assert client.digest() == "abc"


def test_modello_non_installato(monkeypatch):
    monkeypatch.setattr(ollama, "Client", ClientSostituto)
    with pytest.raises(OllamaError, match="ollama pull qwen3-embedding:0.6b"):
        ClientOllama("qwen3-embedding:0.6b").digest()


def test_server_spento(client):
    client._client.errore = ConnectionError("rifiutata")
    with pytest.raises(OllamaError, match="Ollama non risponde"):
        client.embed(["testo"])


def test_modello_assente_in_embed(client):
    client._client.errore = ollama.ResponseError("model not found", 404)
    with pytest.raises(OllamaError, match="non installato"):
        client.embed(["testo"])


def test_numero_di_vettori_diverso_dai_testi(client):
    with pytest.raises(OllamaError, match="1 embedding per 2 testi"):
        client.embed(["a", "b"])
