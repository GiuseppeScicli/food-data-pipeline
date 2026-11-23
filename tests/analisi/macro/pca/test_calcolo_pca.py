"""Imputazione per mediana di categoria e PCA su casi calcolati a mano."""

import numpy as np
import pandas as pd
import pytest

from analisi.macro.pca.calcolo import (
    MedianaNonCalcolabileError,
    esegui_pca,
    fattore_scala_frecce,
    gruppi_estremi,
    imputa_mediana_per_categoria,
)


pytestmark = pytest.mark.unit

FIBRA = "Fibra totale (g)"


def _tabella(categorie, fibra):
    return pd.DataFrame({
        "codice_alimento": [f"{i:06d}" for i in range(len(fibra))],
        "nome_alimento": [f"Alimento {i}" for i in range(len(fibra))],
        "categoria": categorie,
        "Proteine (g)": [1.0] * len(fibra),
        FIBRA: fibra,
    })


def test_mediana_calcolata_sui_valori_osservati_della_categoria():
    tabella = _tabella(
        ["A", "A", "A", "A", "B", "B"],
        [1.0, 3.0, np.nan, 10.0, 2.0, np.nan],
    )
    imputata, mediane, imputazioni = imputa_mediana_per_categoria(tabella, [FIBRA])

    assert imputata[FIBRA].tolist() == [1.0, 3.0, 3.0, 10.0, 2.0, 2.0]
    assert mediane == {FIBRA: {
        "A": {"mediana": 3.0, "numero_valori_osservati": 3, "numero_valori_imputati": 1},
        "B": {"mediana": 2.0, "numero_valori_osservati": 1, "numero_valori_imputati": 1},
    }}
    assert [(v["codice_alimento"], v["categoria"], v["valore_imputato"]) for v in imputazioni] == [
        ("000002", "A", 3.0), ("000005", "B", 2.0),
    ]
    # L'originale non viene modificato.
    assert tabella[FIBRA].isna().sum() == 2


def test_mediana_non_usa_altre_categorie():
    # La mediana globale dei valori osservati sarebbe 50; per la categoria B è 1.
    tabella = _tabella(["A", "A", "A", "B", "B"], [50.0, 60.0, 70.0, 1.0, np.nan])
    imputata, _, _ = imputa_mediana_per_categoria(tabella, [FIBRA])
    assert imputata[FIBRA].iloc[4] == 1.0


def test_senza_mancanti_non_imputa():
    tabella = _tabella(["A", "B"], [1.0, 2.0])
    imputata, mediane, imputazioni = imputa_mediana_per_categoria(tabella, [FIBRA])
    assert imputata[FIBRA].tolist() == [1.0, 2.0]
    assert mediane == {} and imputazioni == []


def test_categoria_senza_valori_osservati_blocca():
    tabella = _tabella(["A", "B", "B"], [1.0, np.nan, np.nan])
    with pytest.raises(MedianaNonCalcolabileError, match="'B'"):
        imputa_mediana_per_categoria(tabella, [FIBRA])


def test_imputazione_rifiuta_input_non_validi():
    tabella = _tabella(["A", None], [1.0, np.nan])
    with pytest.raises(ValueError, match="categoria"):
        imputa_mediana_per_categoria(tabella, [FIBRA])
    with pytest.raises(KeyError, match="Inesistente"):
        imputa_mediana_per_categoria(_tabella(["A"], [1.0]), ["Inesistente"])
    with pytest.raises(TypeError):
        imputa_mediana_per_categoria(_tabella(["A"], [1.0]), FIBRA)


def test_pca_su_caso_calcolato_a_mano_senza_standardizzazione():
    # Covarianza diagonale: var(x) = 4/3, var(y) = 1/3 (denominatore n − 1).
    # Le componenti sono gli assi; con la standardizzazione le quote sarebbero 50 % e 50 %.
    valori = np.array([[0.0, 0.0], [2.0, 0.0], [0.0, 1.0], [2.0, 1.0]])
    risultato = esegui_pca(valori)

    assert risultato.varianza_totale == pytest.approx(5 / 3)
    assert risultato.varianza_spiegata == pytest.approx([4 / 3, 1 / 3])
    assert risultato.rapporto_varianza_spiegata == pytest.approx([0.8, 0.2])
    assert risultato.rapporto_cumulato == pytest.approx([0.8, 1.0])
    assert np.abs(risultato.componenti) == pytest.approx(np.eye(2))
    assert risultato.media == pytest.approx([1.0, 0.5])
    assert np.abs(risultato.punteggi[:, 0]) == pytest.approx([1.0] * 4)
    assert risultato.scarto_scomposizione_varianza == pytest.approx(0.0, abs=1e-12)


def test_pca_varianze_sommano_alla_varianza_totale_e_punteggi_coerenti():
    generatore = np.random.default_rng(0)
    valori = generatore.gamma(2.0, 5.0, size=(40, 5)) * [1, 3, 5, 0.2, 0.5]
    risultato = esegui_pca(valori)

    assert risultato.varianza_spiegata.sum() == pytest.approx(valori.var(axis=0, ddof=1).sum())
    assert risultato.rapporto_varianza_spiegata.sum() == pytest.approx(1.0)
    assert np.all(np.diff(risultato.varianza_spiegata) <= 1e-12)
    centrati = valori - valori.mean(axis=0)
    assert risultato.punteggi == pytest.approx(centrati @ risultato.componenti.T)
    assert risultato.componenti @ risultato.componenti.T == pytest.approx(np.eye(5), abs=1e-10)


def test_pca_rifiuta_dati_non_validi():
    with pytest.raises(ValueError, match="non finiti"):
        esegui_pca([[1.0, np.nan], [2.0, 3.0]])
    with pytest.raises(ValueError, match="due osservazioni"):
        esegui_pca([[1.0, 2.0]])
    with pytest.raises(ValueError, match="nulla"):
        esegui_pca([[1.0, 2.0], [1.0, 2.0]])
    with pytest.raises(ValueError, match="due variabili"):
        esegui_pca([[1.0], [2.0]])


def test_fattore_scala_frecce():
    # Punteggio più lontano a distanza 5; freccia più lunga di lunghezza 1 -> 0,8 · 5 / 1.
    punteggi = np.array([[3.0, 4.0], [1.0, 0.0]])
    componenti = np.array([[1.0, 0.0], [0.0, 0.5]])
    assert fattore_scala_frecce(punteggi, componenti) == pytest.approx(4.0)
    assert fattore_scala_frecce(punteggi, componenti, quota=1.0) == pytest.approx(5.0)
    with pytest.raises(ValueError):
        fattore_scala_frecce(punteggi, componenti, quota=0)


def test_gruppi_estremi_ordinati_per_distanza_dall_origine():
    punteggi = np.array([[1.0, 0.0, 99.0], [0.0, -6.0, 0.0], [3.0, 4.0, 0.0], [0.5, 0.5, 0.0]])
    assert gruppi_estremi(punteggi, 2) == [[1], [2]]  # la terza colonna non conta
    assert gruppi_estremi(punteggi, 10) == [[1], [2], [0], [3]]
    assert gruppi_estremi(punteggi, 0) == []


def test_gruppi_estremi_uniscono_i_punti_vicini():
    # Regressione: gli oli, con composizione identica o quasi, occupavano le
    # etichette con nomi sovrapposti nello stesso punto.
    punteggi = np.array([
        [0.0, 100.0], [50.0, 0.0], [0.0, 100.0], [0.5, 99.0], [0.0, 90.0], [1.0, 1.0],
    ])
    # Raggio di vicinanza: 0,03 · 100 = 3 -> [0.5, 99] si unisce, [0, 90] no.
    assert gruppi_estremi(punteggi, 3) == [[0, 2, 3], [4], [1]]
    assert gruppi_estremi(punteggi, 3, quota_vicinanza=0.15) == [[0, 2, 3, 4], [1], [5]]
    assert gruppi_estremi(punteggi, 3, quota_vicinanza=0) == [[0, 2], [3], [4]]
