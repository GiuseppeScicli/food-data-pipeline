# Metodo

## K-means

Per ogni K da 2 a 66 si esegue
`KMeans(n_clusters=K, init="k-means++", n_init=50, max_iter=300, random_state=42)`
(algoritmo di Lloyd di scikit-learn) sulla matrice alimenti × 3 macronutrienti.
K = 1 non richiede calcolo: un solo cluster, W = T. Il calcolo arriva a K = 65
come i grafici del gerarchico (`K_MAX_CALCOLO`, uguale a `K_MASSIMO` del
gerarchico); K = 66 serve solo a calcolare la variazione di W a K = 65 con la
stessa definizione del gerarchico
(vedi [Indicatori](03_indicatori.md#variazioni-di-w-come-nel-gerarchico)) e non
compare negli output, salvo `varianza_intracluster_k_supporto` nel riepilogo.

## Nessuna standardizzazione, distanza euclidea

Come nel gerarchico, i valori sono usati in g per 100 g senza standardizzare.
Il k-means minimizza la somma dei quadrati delle distanze euclidee dai
centroidi, quindi i nutrienti con varianza maggiore (carboidrati e lipidi)
pesano di più. La scelta e le sue conseguenze sono in
[Metodo del gerarchico](../clustering_gerarchico/02_metodo.md).

## Inizializzazione e riproducibilità

- `k-means++` sceglie i centroidi iniziali lontani tra loro.
- `n_init = 50`: per ogni K il k-means riparte da 50 inizializzazioni e tiene
  la soluzione con W minima. Riduce il rischio di ottimi locali, che possono
  rendere W non decrescente al crescere di K: lo script lo segnala in
  `avvisi` del riepilogo. Nell'esecuzione attuale succede una volta, da
  K = 63 a 64 (W da 9,82 a 9,88): con molti cluster piccoli le 50
  inizializzazioni non sempre trovano la soluzione migliore.
- `random_state = 42`: a parità di dati e di versione di scikit-learn i
  risultati sono identici a ogni esecuzione. L'Excel ricalcola le partizioni e
  verifica che coincidano con il CSV; il risultato è stato verificato identico
  anche cambiando il numero di thread (`OMP_NUM_THREADS`).

Se KMeans trova meno di K cluster distinti (punti duplicati) l'esecuzione si
blocca con `KMeansNonCoerenteError`.

Su Windows con MKL scikit-learn può emettere l'avviso
`KMeans is known to have a memory leak on Windows with MKL`: non influisce sui
risultati e si evita impostando `OMP_NUM_THREADS=1` prima dell'esecuzione.

## Differenza strutturale dal gerarchico

Le partizioni del gerarchico sono **annidate**: passando da K − 1 a K si
divide un solo cluster. Le partizioni k-means sono calcolate in modo
indipendente per ogni K e **non sono annidate**: alimenti possono spostarsi tra
più cluster. Per questo:

- non esistono distanze di fusione né dendrogrammi;
- la numerazione dei cluster è ricostruita abbinando ogni partizione alla
  precedente (vedi [Numerazione](03_indicatori.md#numerazione-e-colori-dei-cluster));
- l'Excel mostra, per ogni cluster, da quale cluster di K − 1 proviene in
  prevalenza e quanti alimenti cambiano cluster.

---

[Indice del k-means](README.md)
