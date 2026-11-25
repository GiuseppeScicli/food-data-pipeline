"""Grafici della varianza spiegata (prime componenti) e cumulata (tutte, con soglie)."""

import numpy as np
import pytest

from analisi.semantica.pca.grafici import grafico_varianza_cumulata, grafico_varianza_spiegata_prime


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
