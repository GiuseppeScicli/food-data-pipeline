"""Grafici della varianza spiegata (prime componenti) e cumulata (tutte, con soglie)."""

import numpy as np
import pytest

from analisi.semantica.pca.grafici import grafico_varianza_cumulata, grafico_varianza_spiegata_prime
from analisi.semantica.pca.grafici_interattivi import proiezione_3d


pytestmark = pytest.mark.unit

FIRMA_PNG = b"\x89PNG"


def _rapporto(numero=60):
    valori = 0.9 ** np.arange(numero)
    return valori / valori.sum()


def test_grafico_prime_componenti_crea_un_png(tmp_path):
    percorso = grafico_varianza_spiegata_prime(_rapporto(), tmp_path / "g" / "v.png", numero_componenti=30)
    assert percorso.read_bytes()[:4] == FIRMA_PNG


def test_grafico_prime_componenti_con_n_maggiore_delle_componenti(tmp_path):
    percorso = grafico_varianza_spiegata_prime(_rapporto(4), tmp_path / "v.png", numero_componenti=30)
    assert percorso.read_bytes()[:4] == FIRMA_PNG


def test_grafico_cumulato_ignora_le_soglie_non_raggiunte(tmp_path):
    percorso = grafico_varianza_cumulata(
        _rapporto(), tmp_path / "c.png", soglie_raggiunte={0.8: 15, 0.9: 22, 0.99: None},
    )
    assert percorso.read_bytes()[:4] == FIRMA_PNG


@pytest.mark.parametrize("rapporto", [[], [np.inf, 0.1]])
def test_rapporto_non_valido(tmp_path, rapporto):
    with pytest.raises(ValueError):
        grafico_varianza_spiegata_prime(rapporto, tmp_path / "v.png")
    with pytest.raises(ValueError):
        grafico_varianza_cumulata(rapporto, tmp_path / "c.png", soglie_raggiunte={})
    assert not any(tmp_path.iterdir())


def test_numero_componenti_non_valido(tmp_path):
    with pytest.raises(ValueError, match="almeno 1"):
        grafico_varianza_spiegata_prime(_rapporto(), tmp_path / "v.png", numero_componenti=0)


def test_proiezione_3d_crea_un_html_con_le_chiavi(tmp_path):
    punteggi = np.random.default_rng(0).standard_normal((5, 4))
    figura, percorso = proiezione_3d(
        punteggi, _rapporto(4), [f"Chiave {i}" for i in range(5)], [1, 2, 3, 4, 5],
        tmp_path / "g" / "p.html",
    )
    assert "<html" in percorso.read_text(encoding="utf-8")[:200].lower()
    (traccia,) = figura.data  # solo i punti: nessuna freccia dei loadings
    assert traccia.type == "scatter3d"
    assert np.allclose(traccia.z, punteggi[:, 2])
    assert "Chiave 3" in traccia.text[3] and "Alimenti: 4" in traccia.text[3]
    assert figura.layout.scene.xaxis.title.text.startswith("PC1 (")


@pytest.mark.parametrize("colonne, nomi", [(2, 5), (4, 4)])
def test_proiezione_3d_input_non_validi(tmp_path, colonne, nomi):
    with pytest.raises(ValueError):
        proiezione_3d(np.zeros((5, colonne)), _rapporto(4)[:colonne], ["x"] * nomi, [1] * nomi,
                      tmp_path / "p.html")
    assert not any(tmp_path.iterdir())
