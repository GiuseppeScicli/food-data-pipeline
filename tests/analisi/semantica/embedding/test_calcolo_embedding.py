"""Testo da embeddare, impronta, normalizzazione e riuso."""

import numpy as np
import pandas as pd
import pytest

from analisi.semantica.embedding.calcolo import (
    EmbeddingNonValidoError,
    costruisci_testo,
    impronta,
    normalizza_l2,
    pianifica,
)


pytestmark = [pytest.mark.unit]


def _valide():
    return pd.DataFrame(
        [(1, "Cicoria", "Al palato il gusto è amaro.", 3), (2, "Mela", "Al palato il gusto è dolce.", 5)],
        columns=["id_chiave", "nome", "descrizione", "numero_alimenti"],
    )


def test_testo_unisce_nome_e_descrizione_con_etichette():
    assert costruisci_testo("Patè", "Al palato, umami.") == "Alimento: Patè. Sapore: Al palato, umami."


def test_impronta_cambia_con_testo_modello_o_digest():
    base = impronta("t", "m", "d")
    assert base == impronta("t", "m", "d")
    assert len({base, impronta("t2", "m", "d"), impronta("t", "m2", "d"), impronta("t", "m", "d2")}) == 4


def test_normalizzazione_porta_a_norma_uno():
    matrice = normalizza_l2([[3.0, 4.0], [0.0, 2.0]])
    np.testing.assert_allclose(matrice, [[0.6, 0.8], [0.0, 1.0]])


@pytest.mark.parametrize(
    "vettori",
    [[], [[1.0, 2.0], [1.0]], [[]], [[1.0, float("nan")]], [[0.0, 0.0]]],
    ids=["vuoto", "dimensioni_diverse", "vettore_vuoto", "non_finito", "norma_zero"],
)
def test_normalizzazione_rifiuta_vettori_non_validi(vettori):
    with pytest.raises(EmbeddingNonValidoError):
        normalizza_l2(vettori)


def test_pianifica_senza_parquet_precedente_calcola_tutto():
    tabella, riusati = pianifica(_valide(), None, "m", "d")
    assert riusati == {}
    assert tabella["testo_embedding"].tolist() == [
        "Alimento: Cicoria. Sapore: Al palato il gusto è amaro.",
        "Alimento: Mela. Sapore: Al palato il gusto è dolce.",
    ]


def test_pianifica_riusa_solo_impronte_identiche():
    tabella, _ = pianifica(_valide(), None, "m", "d")
    precedente = pd.DataFrame({
        "impronta": [tabella["impronta"][0], "impronta-vecchia"],
        "embedding": [np.array([1.0, 0.0]), np.array([0.0, 1.0])],
    })
    modificate = _valide()
    modificate.loc[1, "descrizione"] = "Al palato il gusto è acidulo."

    _, riusati = pianifica(modificate, precedente, "m", "d")
    assert list(riusati) == [tabella["impronta"][0]]

    _, riusati_altro_digest = pianifica(_valide(), precedente, "m", "nuovo-digest")
    assert riusati_altro_digest == {}
