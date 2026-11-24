"""Calcoli del clustering gerarchico: fusioni, varianze e bilanciamento delle partizioni.

Le formule sono documentate in docs/analisi_macronutrienti/clustering_gerarchico/03_indicatori.md. Con n
osservazioni, per una partizione in cluster C_1..C_K:

- varianza intracluster  W = (1/n) · Σ_k Σ_{i∈C_k} ||x_i − c_k||²
- varianza tra cluster   B = (1/n) · Σ_k |C_k| · ||c_k − c||²
- varianza totale        T = (1/n) · Σ_i ||x_i − c||² = W + B

dove c_k è il centroide del cluster e c il centroide globale. La scomposizione
T = W + B è verificata a ogni fusione.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import is_valid_linkage, linkage


METODI_LINKAGE_VALIDI = frozenset(
    {"single", "complete", "average", "weighted", "centroid", "median", "ward"}
)
TOLLERANZA_RELATIVA_VARIANZA = 1e-9


class ScomposizioneVarianzaError(RuntimeError):
    """W + B non coincide con la varianza totale: i calcoli non sono coerenti."""


def _matrice_finita(valori, nome="valori"):
    try:
        matrice = np.asarray(valori, dtype=float)
    except (TypeError, ValueError) as errore:
        raise ValueError(f"{nome} deve contenere dati numerici.") from errore
    if matrice.ndim != 2 or min(matrice.shape) < 1:
        raise ValueError(f"{nome} deve essere una matrice numerica bidimensionale.")
    if not np.isfinite(matrice).all():
        raise ValueError(f"{nome} contiene dati non finiti.")
    return matrice


def calcola_varianza_totale(valori) -> float:
    """Varianza totale T: media dei quadrati delle distanze dal centroide globale."""
    matrice = _matrice_finita(valori)
    return float(np.square(matrice - matrice.mean(axis=0)).sum() / len(matrice))


def calcola_varianze_partizione(valori, partizione) -> tuple[float, float]:
    """Restituisce (W, B) per una partizione data come sequenze di indici di riga.

    Ogni osservazione deve comparire in un solo cluster e nessun cluster può essere vuoto.
    """
    matrice = _matrice_finita(valori)
    if isinstance(partizione, str):
        raise TypeError("partizione deve essere una sequenza di cluster.")
    cluster = [list(elementi) for elementi in partizione]
    if not cluster or any(not elementi for elementi in cluster):
        raise ValueError("partizione deve contenere cluster non vuoti.")
    indici = []
    for elementi in cluster:
        for indice in elementi:
            if isinstance(indice, (bool, np.bool_)) or not isinstance(indice, (int, np.integer)):
                raise TypeError("Gli indici della partizione devono essere interi.")
            indici.append(int(indice))
    n = len(matrice)
    if sorted(indici) != list(range(n)):
        raise ValueError("partizione deve includere ogni osservazione una sola volta.")

    centroide_globale = matrice.mean(axis=0)
    intra = 0.0
    tra = 0.0
    for elementi in cluster:
        valori_cluster = matrice[elementi]
        centroide = valori_cluster.mean(axis=0)
        intra += np.square(valori_cluster - centroide).sum()
        tra += len(elementi) * np.square(centroide - centroide_globale).sum()
    return float(intra / n), float(tra / n)


def calcola_dispersione_cluster(valori_cluster) -> dict:
    """Varianze di popolazione (divisore n_k) di un cluster dato come matrice osservazioni × variabili.

    Restituisce:
    - ``varianze``: varianza di ogni variabile, (1/n_k) · Σ_i (x_ij − c_kj)²;
    - ``varianza_totale``: (1/n_k) · Σ_i ||x_i − c_k||², somma delle varianze delle variabili;
    - ``deviazione_standard_totale``: radice della varianza totale.

    Con questa definizione W = Σ_k (n_k / n) · varianza_totale_k. Un cluster di un
    solo elemento ha varianze nulle.
    """
    matrice = _matrice_finita(valori_cluster, "valori_cluster")
    varianze = np.square(matrice - matrice.mean(axis=0)).mean(axis=0)
    totale = float(varianze.sum())
    return {
        "varianze": [float(v) for v in varianze],
        "varianza_totale": totale,
        "deviazione_standard_totale": float(np.sqrt(totale)),
    }


def verifica_scomposizione_varianza(intra, tra, totale, *, iterazione=None) -> float:
    """Controlla che W + B = T a meno di errori di arrotondamento; restituisce lo scarto."""
    scarto = abs(intra + tra - totale)
    if scarto > TOLLERANZA_RELATIVA_VARIANZA * max(abs(totale), 1.0):
        dove = f" all'iterazione {iterazione}" if iterazione is not None else ""
        raise ScomposizioneVarianzaError(
            f"Scomposizione della varianza non coerente{dove}: "
            f"W + B = {intra + tra!r}, T = {totale!r}."
        )
    return float(scarto)


def calcola_numerosita_cluster(composizione_cluster) -> dict:
    """Numerosità dei cluster e indicatori di bilanciamento della partizione."""
    if isinstance(composizione_cluster, str):
        raise TypeError("composizione_cluster deve essere una sequenza di cluster.")
    cluster = [list(elementi) for elementi in composizione_cluster]
    if not cluster:
        raise ValueError("composizione_cluster deve contenere almeno un cluster.")
    if any(not elementi for elementi in cluster):
        raise ValueError("composizione_cluster non può contenere cluster vuoti.")

    per_cluster = [len(elementi) for elementi in cluster]
    numerosita = np.asarray(per_cluster, dtype=float)
    media = float(numerosita.mean())
    deviazione = float(numerosita.std(ddof=0))
    minimo = int(numerosita.min())
    massimo = int(numerosita.max())
    return {
        "numero_osservazioni_per_cluster": per_cluster,
        "numero_medio_osservazioni_cluster": media,
        "deviazione_standard_osservazioni_cluster": deviazione,
        "numero_minimo_osservazioni_cluster": minimo,
        "numero_massimo_osservazioni_cluster": massimo,
        "coefficiente_variazione_osservazioni_cluster": deviazione / media,
        "rapporto_massimo_minimo_osservazioni_cluster": massimo / minimo,
    }


def calcola_linkage(valori, metodo="complete"):
    """Matrice di linkage di SciPy con distanza euclidea sui valori grezzi."""
    if not isinstance(metodo, str) or metodo not in METODI_LINKAGE_VALIDI:
        raise ValueError(
            "metodo di linkage non valido. Valori ammessi: "
            + ", ".join(sorted(METODI_LINKAGE_VALIDI))
        )
    matrice = _matrice_finita(valori)
    if len(matrice) < 2:
        raise ValueError("Servono almeno due osservazioni per il clustering.")
    return linkage(matrice, method=metodo, metric="euclidean")


def _verifica_linkage(matrice_linkage, numero_etichette):
    matrice = _matrice_finita(matrice_linkage, "matrice_linkage")
    forma_attesa = (numero_etichette - 1, 4)
    if matrice.shape != forma_attesa:
        raise ValueError(
            f"matrice_linkage deve avere forma {forma_attesa}, non {matrice.shape}."
        )
    if not is_valid_linkage(matrice):
        raise ValueError("matrice_linkage non è una matrice di linkage valida.")
    return matrice


def _verifica_etichette(etichette):
    if isinstance(etichette, str):
        raise TypeError("etichette deve essere una sequenza, non una stringa.")
    etichette = list(etichette)
    if len(etichette) < 2:
        raise ValueError("Sono necessarie almeno due etichette.")
    if any(not isinstance(e, str) or not e.strip() for e in etichette):
        raise ValueError("Ogni etichetta deve essere una stringa non vuota.")
    etichette = [e.strip() for e in etichette]
    if len(set(etichette)) != len(etichette):
        raise ValueError("etichette contiene valori duplicati.")
    return etichette


def radici_per_partizione(matrice_linkage, massimo_k):
    """Genera (K, radici) da K=1 a min(massimo_k, n) annullando le fusioni in ordine inverso.

    Le radici sono gli identificativi dei nodi del dendrogramma che formano la
    partizione in K cluster, nell'ordine della numerazione dei cluster: quando un
    cluster si divide, il figlio più numeroso eredita la posizione (e quindi numero
    e colore) del padre; a parità prevale quello con l'indice foglia minimo. Il
    nuovo cluster prende il numero K.
    """
    matrice = np.asarray(matrice_linkage, dtype=float)
    n = len(matrice) + 1
    dimensioni = [1] * n
    minimi = list(range(n))
    for sinistro, destro, _, _ in matrice:
        a, b = int(sinistro), int(destro)
        dimensioni.append(dimensioni[a] + dimensioni[b])
        minimi.append(min(minimi[a], minimi[b]))
    radici = [2 * n - 2]
    yield 1, tuple(radici)
    for k in range(2, min(massimo_k, n) + 1):
        nodo = max(radici)
        posizione = radici.index(nodo)
        figli = [int(i) for i in matrice[nodo - n, :2]]
        figli.sort(key=lambda i: (-dimensioni[i], minimi[i]))
        radici[posizione] = figli[0]
        radici.append(figli[1])
        yield k, tuple(radici)


def membri_nodi(matrice_linkage, n):
    """Lista degli indici di riga contenuti in ogni nodo (foglie e fusioni)."""
    membri = [[i] for i in range(n)]
    for sinistro, destro, _, _ in np.asarray(matrice_linkage, dtype=float):
        membri.append(membri[int(sinistro)] + membri[int(destro)])
    return membri


def ricostruisci_fusioni_cluster(matrice_linkage, etichette, valori) -> pd.DataFrame:
    """Una riga per fusione con la partizione risultante e i suoi indicatori.

    Per ogni fusione: cluster uniti, distanza e sue variazioni, W e B con le
    variazioni di W, composizione e numerosità della partizione. Alla prima fusione
    la distanza e la varianza precedenti valgono zero e le variazioni percentuali
    sono zero per convenzione. Composizioni e numerosità seguono la numerazione dei
    cluster usata nei dendrogrammi. Solleva ScomposizioneVarianzaError se a una
    fusione W + B differisce dalla varianza totale.
    """
    etichette = _verifica_etichette(etichette)
    matrice = _verifica_linkage(matrice_linkage, len(etichette))
    matrice_valori = _matrice_finita(valori)
    if matrice_valori.shape[0] != len(etichette):
        raise ValueError("valori deve avere una riga per ogni etichetta.")

    n = len(etichette)
    totale = calcola_varianza_totale(matrice_valori)
    membri = membri_nodi(matrice, n)
    attivi = set(range(n))
    fusioni = []
    intra_precedente = 0.0
    distanza_precedente = 0.0

    for indice, (sx, dx, distanza, numerosita) in enumerate(matrice):
        iterazione = indice + 1
        id_sx, id_dx = int(sx), int(dx)
        if id_sx not in attivi or id_dx not in attivi or id_sx == id_dx:
            raise ValueError(f"Fusione non valida all'iterazione {iterazione}.")
        id_nuovo = n + indice
        if int(numerosita) != len(membri[id_nuovo]):
            raise ValueError(f"Numerosità incoerente all'iterazione {iterazione}.")
        attivi -= {id_sx, id_dx}
        attivi.add(id_nuovo)
        numero_cluster = n - iterazione

        intra, tra = calcola_varianze_partizione(
            matrice_valori, [membri[nodo] for nodo in attivi]
        )
        verifica_scomposizione_varianza(intra, tra, totale, iterazione=iterazione)

        variazione_distanza = float(distanza) - distanza_precedente
        variazione_intra = intra - intra_precedente
        composizione = [
            [etichette[i] for i in membri[nodo]]
            for nodo in sorted(attivi, key=lambda nodo: min(membri[nodo]))
        ]
        fusioni.append(
            {
                "iterazione": iterazione,
                "id_cluster_sinistro": id_sx,
                "cluster_sinistro": [etichette[i] for i in membri[id_sx]],
                "id_cluster_destro": id_dx,
                "cluster_destro": [etichette[i] for i in membri[id_dx]],
                "distanza": float(distanza),
                "variazione_assoluta_distanza": variazione_distanza,
                "variazione_percentuale_distanza": (
                    variazione_distanza / distanza_precedente * 100
                    if distanza_precedente != 0 else 0.0
                ),
                "varianza_intracluster": intra,
                "variazione_assoluta_varianza_intracluster": variazione_intra,
                "variazione_percentuale_varianza_intracluster": (
                    variazione_intra / intra_precedente * 100
                    if intra_precedente != 0 else 0.0
                ),
                "varianza_tra_cluster": tra,
                "varianza_totale": totale,
                "composizione_cluster": composizione,
                **calcola_numerosita_cluster(composizione),
                "id_nuovo_cluster": id_nuovo,
                "nuovo_cluster": [etichette[i] for i in membri[id_nuovo]],
                "numero_osservazioni_nuovo_cluster": int(numerosita),
                "numero_cluster": numero_cluster,
            }
        )
        intra_precedente = intra
        distanza_precedente = float(distanza)

    # Riordina composizioni e numerosità secondo la numerazione dei dendrogrammi.
    for k, radici in radici_per_partizione(matrice, n):
        if k == n:
            continue
        riga = fusioni[n - k - 1]
        riga["composizione_cluster"] = [[etichette[i] for i in membri[r]] for r in radici]
        riga["numero_osservazioni_per_cluster"] = [len(membri[r]) for r in radici]
    return pd.DataFrame(fusioni)


def aggiungi_nomi_alle_fusioni(fusioni: pd.DataFrame, nomi_per_codice: dict) -> pd.DataFrame:
    """Affianca a ogni colonna di codici la corrispondente colonna di nomi degli alimenti."""
    colonne = {
        "cluster_sinistro": "nomi_cluster_sinistro",
        "cluster_destro": "nomi_cluster_destro",
        "nuovo_cluster": "nomi_nuovo_cluster",
    }
    mancanti = [c for c in [*colonne, "composizione_cluster"] if c not in fusioni.columns]
    if mancanti:
        raise KeyError("Colonne mancanti nelle fusioni: " + ", ".join(mancanti))

    codici = {codice for lista in fusioni["nuovo_cluster"] for codice in lista}
    for colonna in colonne:
        codici.update(codice for lista in fusioni[colonna] for codice in lista)
    senza_nome = sorted(codici - set(nomi_per_codice))
    if senza_nome:
        raise KeyError("Codici alimento senza nome: " + ", ".join(senza_nome))

    risultato = fusioni.copy()
    for colonna, colonna_nomi in colonne.items():
        risultato[colonna_nomi] = risultato[colonna].apply(
            lambda lista: [nomi_per_codice[c] for c in lista]
        )
    risultato["nomi_composizione_cluster"] = risultato["composizione_cluster"].apply(
        lambda partizione: [[nomi_per_codice[c] for c in cluster] for cluster in partizione]
    )
    ordine = []
    for colonna in fusioni.columns:
        ordine.append(colonna)
        if colonna in colonne:
            ordine.append(colonne[colonna])
        if colonna == "composizione_cluster":
            ordine.append("nomi_composizione_cluster")
    return risultato[ordine]


def storia_divisioni(matrice_linkage, etichette, valori, k_massimo) -> list[dict]:
    """Legge il dendrogramma dall'alto: una voce per ogni K da 2 a k_massimo.

    Passando da K − 1 a K cluster si divide un solo cluster. Il figlio più
    numeroso conserva il numero del padre, l'altro diventa il cluster K (stessa
    numerazione dei dendrogrammi e del CSV delle fusioni). Ogni voce contiene:

    - ``k``, ``composizione``: la partizione in K cluster (liste di etichette,
      in ordine di numero del cluster);
    - ``cluster_diviso``, ``numerosita_cluster_diviso``: numero e dimensione del
      cluster che si divide;
    - ``numerosita_figlio_conservato`` (resta con il numero del padre) e
      ``numerosita_nuovo_cluster`` (prende il numero K);
    - ``distanza``: altezza del nodo che si divide (distanza della fusione
      corrispondente);
    - ``varianza_intracluster_prima`` (K − 1 cluster), ``varianza_intracluster``
      (K cluster), ``riduzione_varianza_intracluster`` e ``r2`` = B / T.
    """
    etichette = _verifica_etichette(etichette)
    matrice = _verifica_linkage(matrice_linkage, len(etichette))
    matrice_valori = _matrice_finita(valori)
    n = len(etichette)
    if matrice_valori.shape[0] != n:
        raise ValueError("valori deve avere una riga per ogni etichetta.")
    if not isinstance(k_massimo, int) or isinstance(k_massimo, bool) or not 2 <= k_massimo <= n:
        raise ValueError("k_massimo deve essere un intero tra 2 e il numero di etichette.")

    membri = membri_nodi(matrice, n)
    totale = calcola_varianza_totale(matrice_valori)
    radici = dict(radici_per_partizione(matrice, k_massimo))
    intra_precedente, _ = calcola_varianze_partizione(matrice_valori, [membri[radici[1][0]]])

    storia = []
    for k in range(2, k_massimo + 1):
        prima, dopo = radici[k - 1], radici[k]
        posizioni = [i for i in range(k - 1) if prima[i] != dopo[i]]
        if len(posizioni) != 1:
            raise RuntimeError(f"Divisione non univoca passando a K = {k}.")
        posizione = posizioni[0]
        padre = prima[posizione]
        intra, tra = calcola_varianze_partizione(matrice_valori, [membri[r] for r in dopo])
        verifica_scomposizione_varianza(intra, tra, totale)
        storia.append(
            {
                "k": k,
                "cluster_diviso": posizione + 1,
                "numerosita_cluster_diviso": len(membri[padre]),
                "numerosita_figlio_conservato": len(membri[dopo[posizione]]),
                "numerosita_nuovo_cluster": len(membri[dopo[k - 1]]),
                "distanza": float(matrice[padre - n, 2]),
                "varianza_intracluster_prima": intra_precedente,
                "varianza_intracluster": intra,
                "riduzione_varianza_intracluster": intra_precedente - intra,
                "r2": tra / totale if totale > 0 else 0.0,
                "composizione": [[etichette[i] for i in membri[r]] for r in dopo],
            }
        )
        intra_precedente = intra
    return storia
