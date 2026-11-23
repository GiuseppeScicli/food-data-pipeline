"""Grafici degli indicatori del k-means, con lo stesso stile di quelli del gerarchico.

Riusa ``grafici_indicatori`` del clustering gerarchico con i soli gruppi
applicabili al k-means (varianza e bilanciamento) e l'asse da K = 1 a K massimo.
Il gruppo delle distanze di fusione non ha equivalente nel k-means.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from analisi.macro.clustering.gerarchico.grafici import GRUPPI_INDICATORI, grafici_indicatori


GRUPPI_KMEANS = {nome: GRUPPI_INDICATORI[nome] for nome in ("varianza", "bilanciamento")}


def grafici_indicatori_kmeans(partizioni: pd.DataFrame, percorsi: dict[str, Path], k_massimo) -> dict[str, Path]:
    """Salva ``indicatori_varianza`` e ``indicatori_bilanciamento`` per K da 1 a ``k_massimo``."""
    return grafici_indicatori(partizioni, percorsi, gruppi=GRUPPI_KMEANS, k_massimo=k_massimo)
