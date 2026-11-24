"""Verifiche dell'importatore degli embedding delle chiavi su database SQLite isolato.

Parquet e metadati sono creati in ``tmp_path`` con lo stesso scrittore del
modulo di generazione; nessun accesso a Ollama né al database operativo.
"""

import json

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

from analisi.semantica.embedding.calcolo import TEMPLATE_TESTO, costruisci_testo, impronta
from analisi.semantica.embedding.embedding import scrivi_parquet
from app.core.database import Base
from app.models.alimenti import Chiave, EmbeddingChiave
from database.seeds import import_embedding_chiavi as modulo


pytestmark = pytest.mark.integration

MODELLO, DIGEST = "finto:4b", "sha256:aaa"
CHIAVI = [
    (1, "Mela", "Al palato il gusto è dolce."),
    (2, "Cicoria", "Al palato il gusto è amaro."),
    (3, "Dolce verde", None),
]


def vettore(i, dimensione=4):
    valori = np.arange(1, dimensione + 1, dtype=float) + i
    return valori / np.linalg.norm(valori)


def scrivi_sorgente(cartella, chiavi=CHIAVI, digest=DIGEST, dimensione=4, modifica=None):
    righe = []
    for id_chiave, nome, descrizione in chiavi:
        if descrizione is None:
            continue
        testo = costruisci_testo(nome, descrizione)
        righe.append({
            "id_chiave": id_chiave, "nome": nome, "descrizione": descrizione, "numero_alimenti": 1,
            "testo_embedding": testo, "impronta": impronta(testo, MODELLO, digest),
            "embedding": vettore(id_chiave, dimensione),
        })
    tabella = pd.DataFrame(righe)
    if modifica:
        modifica(tabella)
    parquet = cartella / "embedding_chiavi.parquet"
    metadati = cartella / "embedding_metadata.json"
    scrivi_parquet(tabella, parquet)
    metadati.write_text(json.dumps({
        "modello": MODELLO, "digest_modello": digest, "dimensione_embedding": dimensione,
        "template_testo": TEMPLATE_TESTO, "creato_il": "2026-11-24T18:00:00+00:00",
    }), encoding="utf-8")
    return parquet, metadati


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    motore = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(motore, "connect")
    def attiva_chiavi_esterne(connessione_dbapi, _):
        connessione_dbapi.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(motore)
    sessioni = sessionmaker(bind=motore, autoflush=False)
    with sessioni() as sessione:
        sessione.add_all([Chiave(id=i, nome=n, descrizione=d) for i, n, d in CHIAVI])
        sessione.commit()
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")

    def righe_db():
        with sessioni() as sessione:
            return {
                (r.id_chiave, r.modello): r.embedding
                for r in sessione.scalars(select(EmbeddingChiave))
            }

    def esegui(sql_modifica):
        with sessioni() as sessione:
            sql_modifica(sessione)
            sessione.commit()

    yield {"righe_db": righe_db, "esegui": esegui, "tmp": tmp_path}
    motore.dispose()


def test_importa_tutti_gli_embedding(scenario):
    parquet, metadati = scrivi_sorgente(scenario["tmp"])
    riepilogo = modulo.importa_embedding(parquet, metadati)

    assert riepilogo["stato"] == "importato"
    assert riepilogo["righe_creati"] == {"embedding_chiave": 2}
    righe = scenario["righe_db"]()
    assert set(righe) == {(1, MODELLO), (2, MODELLO)}
    np.testing.assert_array_equal(
        np.asarray(righe[(1, MODELLO)], dtype=np.float32), vettore(1).astype(np.float32)
    )
    report = json.loads((scenario["tmp"] / "report.json").read_text(encoding="utf-8"))
    assert report["stato"] == "importato" and report["controlli"]["persistenza"]["esito"] == "superato"


def test_seconda_importazione_identica_non_cambia_nulla(scenario):
    parquet, metadati = scrivi_sorgente(scenario["tmp"])
    modulo.importa_embedding(parquet, metadati)
    riepilogo = modulo.importa_embedding(parquet, metadati)
    assert riepilogo["righe_invariati"] == {"embedding_chiave": 2}
    assert riepilogo["righe_creati"] == riepilogo["righe_aggiornati"] == {"embedding_chiave": 0}


def test_nuovo_digest_aggiorna_le_righe(scenario):
    modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"]))
    riepilogo = modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"], digest="sha256:bbb"))
    assert riepilogo["righe_aggiornati"] == {"embedding_chiave": 2}


def test_righe_dello_stesso_modello_non_piu_nel_parquet_eliminate(scenario):
    modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"]))
    solo_mela = [CHIAVI[0]]
    riepilogo = modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"], chiavi=solo_mela))
    assert riepilogo["righe_eliminate"] == [2]
    assert set(scenario["righe_db"]()) == {(1, MODELLO)}
    assert any("Cicoria" in avviso["messaggio"] for avviso in riepilogo["avvisi"])


def test_dry_run_non_scrive(scenario):
    riepilogo = modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"]), dry_run=True)
    assert riepilogo["stato"] == "validato"
    assert riepilogo["righe_da_creare"] == {"embedding_chiave": 2}
    assert scenario["righe_db"]() == {}


@pytest.mark.regression
def test_descrizione_cambiata_dopo_la_generazione_blocca_l_import(scenario):
    """Un embedding calcolato sulla vecchia descrizione non deve entrare nel database."""
    parquet, metadati = scrivi_sorgente(scenario["tmp"])

    def cambia(sessione):
        sessione.get(Chiave, 2).descrizione = "Al palato il gusto è amarognolo."

    scenario["esegui"](cambia)
    with pytest.raises(modulo.DiscrepanzaEmbeddingError) as errore:
        modulo.importa_embedding(parquet, metadati)
    assert errore.value.errori == [
        "chiave 'Cicoria' (id 2): descrizione cambiata dopo la generazione, rigenerare l'embedding"
    ]
    assert scenario["righe_db"]() == {}
    report = json.loads((scenario["tmp"] / "report.json").read_text(encoding="utf-8"))
    assert report["stato"] == "errore" and report["rollback_eseguito"] is True


@pytest.mark.parametrize(
    ("modifica", "frammento"),
    [
        pytest.param(lambda t: t.__setitem__("id_chiave", [1, 99]), "non esiste nel database", id="chiave-inesistente"),
        pytest.param(lambda t: t.__setitem__("nome", ["Mela", "Radicchio"]), "si chiama 'Cicoria'", id="nome-diverso"),
        pytest.param(lambda t: t.__setitem__("impronta", ["0" * 64, t["impronta"][1]]), "impronta diversa", id="impronta"),
        pytest.param(lambda t: t.__setitem__("embedding", [np.ones(4) / 2, np.ones(3) / 3 ** 0.5]), "dimensione 3", id="dimensione"),
        pytest.param(lambda t: t.__setitem__("embedding", [np.ones(4), vettore(2)]), "norma diversa da 1", id="norma"),
        pytest.param(lambda t: t.__setitem__("id_chiave", [1, 1]), "duplicata", id="duplicata"),
    ],
)
def test_sorgente_non_coerente_rifiutata(scenario, modifica, frammento):
    parquet, metadati = scrivi_sorgente(scenario["tmp"], modifica=modifica)
    with pytest.raises(modulo.DiscrepanzaEmbeddingError) as errore:
        modulo.importa_embedding(parquet, metadati)
    assert any(frammento in problema for problema in errore.value.errori)
    assert scenario["righe_db"]() == {}


def test_chiave_senza_piu_descrizione_rifiutata(scenario):
    parquet, metadati = scrivi_sorgente(scenario["tmp"])
    scenario["esegui"](lambda s: setattr(s.get(Chiave, 1), "descrizione", None))
    with pytest.raises(modulo.DiscrepanzaEmbeddingError, match="non ha più una descrizione"):
        modulo.importa_embedding(parquet, metadati)


def test_metadati_con_template_diverso_rifiutati(scenario):
    parquet, metadati = scrivi_sorgente(scenario["tmp"])
    contenuto = json.loads(metadati.read_text(encoding="utf-8"))
    contenuto["template_testo"] = "{nome}, {descrizione}"
    metadati.write_text(json.dumps(contenuto), encoding="utf-8")
    with pytest.raises(modulo.DiscrepanzaEmbeddingError, match="template"):
        modulo.importa_embedding(parquet, metadati)


def test_altri_modelli_non_toccati(scenario):
    modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"]))

    def altro_modello(sessione):
        riga = sessione.get(EmbeddingChiave, (1, MODELLO))
        sessione.add(EmbeddingChiave(
            id_chiave=1, modello="altro:0.6b", digest_modello="x", dimensione=4,
            testo_embedding=riga.testo_embedding, impronta="b" * 64,
            embedding=list(riga.embedding), creato_il=riga.creato_il,
        ))

    scenario["esegui"](altro_modello)
    modulo.importa_embedding(*scrivi_sorgente(scenario["tmp"], chiavi=[CHIAVI[0]]))
    assert set(scenario["righe_db"]()) == {(1, MODELLO), (1, "altro:0.6b")}


def test_main_stampa_i_problemi_ed_esce_con_codice_1(scenario, capsys):
    parquet, metadati = scrivi_sorgente(scenario["tmp"])
    scenario["esegui"](lambda s: setattr(s.get(Chiave, 2), "descrizione", "Nuova."))
    assert modulo.main(["--parquet", str(parquet), "--metadati", str(metadati)]) == 1
    assert "descrizione cambiata" in capsys.readouterr().out
