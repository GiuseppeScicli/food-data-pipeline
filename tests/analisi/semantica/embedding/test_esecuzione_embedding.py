"""Esecuzione completa con un client finto: output, riuso, errori e avanzamento.

Nessuna chiamata a Ollama né al database: le chiavi sono costruite in memoria e
gli output sono scritti in ``tmp_path``.
"""

import io
import json

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from analisi.semantica.embedding.avanzamento import Avanzamento, formatta_avanzamento
from analisi.semantica.embedding.caricamento import DatiChiavi
from analisi.semantica.embedding.embedding import genera_embedding, percorsi_output


pytestmark = [pytest.mark.unit]


class ClientFinto:
    def __init__(self, modello="finto:1", digest="sha256:aaa", dimensione=4, risposte_errate=False):
        self.modello = modello
        self._digest = digest
        self.dimensione = dimensione
        self.risposte_errate = risposte_errate
        self.lotti = []

    def digest(self):
        return self._digest

    def embed(self, testi):
        self.lotti.append(list(testi))
        if self.risposte_errate:
            return [[1.0] * self.dimensione] * (len(testi) + 1)
        return [
            [float(len(t)), 1.0, float(sum(map(ord, t)) % 7), 2.0][: self.dimensione]
            for t in testi
        ]


def _dati(numero=5, escluse=True):
    valide = pd.DataFrame(
        [(i, f"Chiave {i:02d}", f"Al palato nota {i}.", i % 3) for i in range(1, numero + 1)],
        columns=["id_chiave", "nome", "descrizione", "numero_alimenti"],
    )
    voci = [{
        "id_chiave": 99, "nome": "Dolce verde", "numero_alimenti": 1,
        "motivo": "descrizione_assente",
        "descrizione_motivo": "la chiave non ha una descrizione del sapore",
    }] if escluse else []
    return DatiChiavi(valide=valide, escluse=voci, numero_chiavi_database=numero + len(voci))


def _leggi_json(percorso):
    return json.loads(percorso.read_text(encoding="utf-8"))


def test_genera_tutti_gli_output(tmp_path):
    client = ClientFinto()
    flusso = io.StringIO()
    riepilogo = genera_embedding(_dati(), client, tmp_path, dimensione_lotto=2, flusso=flusso)
    percorsi = percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert [len(lotto) for lotto in client.lotti] == [2, 2, 1]

    tabella = pq.read_table(percorsi["parquet"]).to_pandas()
    assert tabella.columns.tolist() == [
        "id_chiave", "nome", "descrizione", "numero_alimenti", "testo_embedding", "impronta", "embedding",
    ]
    assert len(tabella) == 5
    assert tabella["testo_embedding"][0] == "Alimento: Chiave 01. Sapore: Al palato nota 1."
    matrice = np.stack(tabella["embedding"].to_numpy())
    assert matrice.dtype == np.float32 and matrice.shape == (5, 4)
    np.testing.assert_allclose(np.linalg.norm(matrice, axis=1), 1.0, rtol=1e-6)

    metadata = _leggi_json(percorsi["json_metadata"])
    assert metadata["modello"] == "finto:1"
    assert metadata["digest_modello"] == "sha256:aaa"
    assert metadata["dimensione_embedding"] == 4
    assert metadata["template_testo"] == "Alimento: {nome}. Sapore: {descrizione}"

    salvato = _leggi_json(percorsi["json_riepilogo"])
    assert salvato["stato"] == "completato"
    assert (salvato["numero_chiavi_calcolate"], salvato["numero_chiavi_riusate"]) == (5, 0)
    assert salvato["numero_chiavi_escluse"] == 1

    errori = _leggi_json(percorsi["json_errori"])
    assert errori["conteggio_per_motivo"] == {"descrizione_assente": 1}
    assert errori["escluse"][0]["nome"] == "Dolce verde"


@pytest.mark.regression
def test_chiave_esclusa_non_e_nel_parquet_ne_inviata_al_modello(tmp_path):
    client = ClientFinto()
    genera_embedding(_dati(), client, tmp_path, flusso=io.StringIO())
    tabella = pq.read_table(percorsi_output(tmp_path)["parquet"]).to_pandas()
    assert "Dolce verde" not in tabella["nome"].tolist()
    assert not any("Dolce verde" in testo for lotto in client.lotti for testo in lotto)


def test_seconda_esecuzione_riusa_e_ricalcola_solo_le_modificate(tmp_path):
    genera_embedding(_dati(), ClientFinto(), tmp_path, flusso=io.StringIO())

    dati = _dati()
    dati.valide.loc[2, "descrizione"] = "Descrizione cambiata."
    client = ClientFinto()
    riepilogo = genera_embedding(dati, client, tmp_path, flusso=io.StringIO())

    assert (riepilogo["numero_chiavi_calcolate"], riepilogo["numero_chiavi_riusate"]) == (1, 4)
    assert client.lotti == [["Alimento: Chiave 03. Sapore: Descrizione cambiata."]]


def test_digest_diverso_ricalcola_tutto(tmp_path):
    genera_embedding(_dati(), ClientFinto(), tmp_path, flusso=io.StringIO())
    riepilogo = genera_embedding(_dati(), ClientFinto(digest="sha256:bbb"), tmp_path, flusso=io.StringIO())
    assert (riepilogo["numero_chiavi_calcolate"], riepilogo["numero_chiavi_riusate"]) == (5, 0)


def test_errore_del_modello_lascia_intatto_il_parquet_precedente(tmp_path):
    genera_embedding(_dati(), ClientFinto(), tmp_path, flusso=io.StringIO())
    percorso = percorsi_output(tmp_path)["parquet"]
    prima = percorso.read_bytes()

    dati = _dati()
    dati.valide.loc[0, "descrizione"] = "Nuova."
    with pytest.raises(ValueError, match="2 vettori per 1 testi"):
        genera_embedding(dati, ClientFinto(risposte_errate=True), tmp_path,
                         dimensione_lotto=1, flusso=io.StringIO())

    assert percorso.read_bytes() == prima
    salvato = _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])
    assert salvato["stato"] == "fallito"
    assert not list(tmp_path.glob(".*.tmp"))


def test_nessuna_chiave_valida_non_esegue(tmp_path):
    dati = _dati(numero=0)
    with pytest.raises(ValueError, match="Nessuna chiave"):
        genera_embedding(dati, ClientFinto(), tmp_path, flusso=io.StringIO())
    assert _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])["stato"] == "non_eseguito"


def test_terminale_mostra_fatti_totale_e_mancanti(tmp_path):
    flusso = io.StringIO()
    genera_embedding(_dati(), ClientFinto(), tmp_path, dimensione_lotto=2, flusso=flusso)
    righe = flusso.getvalue().splitlines()
    assert righe[0].startswith("Chiavi nel database: 6 | escluse: 1 | riusate: 0 | da calcolare: 5")
    assert righe[1].startswith("Embedding chiavi: 0/5 (0,0%) | mancano 5")
    assert righe[2].startswith("Embedding chiavi: 2/5 (40,0%) | mancano 3")
    assert righe[-1].startswith("Embedding chiavi: 5/5 (100,0%) | mancano 0")


def test_formato_avanzamento_con_stima_residua():
    assert formatta_avanzamento(160, 464, 12.0) == (
        "Embedding chiavi: 160/464 (34,5%) | mancano 304 | trascorsi 12 s | stima residua ~23 s"
    )
    assert formatta_avanzamento(10, 10, 75.0) == (
        "Embedding chiavi: 10/10 (100,0%) | mancano 0 | trascorsi 1 min 15 s"
    )


def test_avanzamento_interattivo_riscrive_la_stessa_riga():
    class Terminale(io.StringIO):
        def isatty(self):
            return True

    tempi = iter([0.0, 1.0, 2.0])
    terminale = Terminale()
    avanzamento = Avanzamento(4, terminale, orologio=lambda: next(tempi))
    avanzamento.avvia()
    avanzamento.aggiorna(2)
    avanzamento.aggiorna(2)
    avanzamento.chiudi()
    testo = terminale.getvalue()
    assert testo.count("\r") == 3 and testo.endswith("\n") and testo.count("\n") == 1
    assert "4/4 (100,0%)" in testo
