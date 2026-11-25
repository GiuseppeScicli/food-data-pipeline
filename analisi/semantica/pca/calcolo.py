"""Calcoli specifici della PCA semantica.

La PCA vera e propria è ``analisi.macro.pca.calcolo.esegui_pca`` (dati centrati,
non standardizzati, tutte le componenti, scomposizione della varianza verificata).
Qui si aggiunge solo il numero di componenti necessario per raggiungere una
quota di varianza cumulata. Le scelte sono descritte in
docs/analisi_semantica/pca/02_metodo.md.
"""

from __future__ import annotations

import numpy as np


SOGLIE_PREDEFINITE = (0.80, 0.90, 0.95)
TOLLERANZA_SOGLIA = 1e-12
"""Margine per gli arrotondamenti: una cumulata di 0,8999999999999999 conta come 0,90."""


def componenti_per_soglia(rapporto_varianza, soglie=SOGLIE_PREDEFINITE) -> dict[float, int | None]:
    """Per ogni soglia, il numero minimo di componenti la cui varianza cumulata la raggiunge.

    ``rapporto_varianza`` è la quota di varianza spiegata da ciascuna componente,
    in ordine decrescente come restituita dalla PCA. Una soglia mai raggiunta
    (possibile solo se le quote non sommano a 1) vale ``None``.
    """
    rapporto = np.asarray(rapporto_varianza, dtype=float)
    if rapporto.ndim != 1 or rapporto.size == 0 or not np.isfinite(rapporto).all():
        raise ValueError("rapporto_varianza deve essere un vettore numerico non vuoto.")
    if (rapporto < 0).any():
        raise ValueError("rapporto_varianza non può contenere quote negative.")
    cumulata = np.cumsum(rapporto)
    risultato = {}
    for soglia in soglie:
        soglia = float(soglia)
        if not 0 < soglia <= 1:
            raise ValueError(f"soglia {soglia!r} fuori dall'intervallo (0, 1].")
        raggiunte = np.flatnonzero(cumulata >= soglia - TOLLERANZA_SOGLIA)
        risultato[soglia] = int(raggiunte[0]) + 1 if raggiunte.size else None
    return risultato
