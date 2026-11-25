# Metodo

## K-means

Per ogni K da 2 a 66 si esegue
`KMeans(n_clusters=K, init="k-means++", n_init=50, max_iter=300, random_state=42)`
(algoritmo di Lloyd di scikit-learn) sulla matrice chiavi × 2560 dimensioni.
Il calcolo è quello del k-means dei macronutrienti
(`analisi.macro.clustering.kmeans.calcolo.partizioni_kmeans`), chiamato con i
vettori a norma 1: stessi parametri, stessa numerazione dei cluster, stessi
controlli (T = W + B a ogni K, W non superiore all'inerzia di KMeans / n,
nessun cluster vuoto, nessun avviso di mancata convergenza). K = 1 non richiede
calcolo; K = 66 serve solo per la variazione di W a K = 65 e non compare negli
output (vedi [Metodo del k-means dei macronutrienti](../../analisi_macronutrienti/kmeans/02_metodo.md)).

Una chiave conta come un punto, qualunque sia il numero di alimenti che la usano,
come nel [clustering gerarchico semantico](../clustering_gerarchico/02_metodo.md).
Il numero di alimenti compare solo nei riepiloghi.

## Metrica: k-means euclideo su vettori a norma 1

Il k-means minimizza la varianza intracluster W, cioè la somma dei quadrati delle
distanze euclidee dai centroidi (medie dei cluster). I vettori sono rinormalizzati
a norma 1 dal caricamento, e il calcolo li rinormalizza di nuovo per sicurezza.

**L'obiettivo dipende solo dalle similarità coseno.** Per due vettori di norma 1:

```text
||x_i − x_j||² = 2 (1 − cos(x_i, x_j))
```

e per un cluster C di n_C chiavi con centroide c la somma dei quadrati si scrive
con le distanze tra le coppie:

```text
Σ_{i∈C} ||x_i − c||² = (1 / 2n_C) Σ_{i,j∈C} ||x_i − x_j||²
                     = (1 / n_C) Σ_{i,j∈C} (1 − cos(x_i, x_j))
                     = n_C (1 − ||c||²)
```

Quindi W = (1/n) Σ_C Σ_{i∈C} ||x_i − c||² è funzione solo dei coseni tra le
chiavi: minimizzarlo significa cercare cluster con alta similarità coseno media
tra i membri, pesata per la numerosità. È lo stesso W che il gerarchico semantico
calcola per ogni K, quindi i due metodi sono confrontabili sullo stesso indicatore.
Un test verifica l'identità su dati sintetici.

**Non è lo spherical k-means.** Lo spherical k-means rinormalizza i centroidi a
norma 1 e assegna ogni chiave al centroide con coseno massimo. Qui i centroidi
sono medie, di norma minore di 1 (tanto più piccola quanto più il cluster è
disperso), e l'assegnazione usa ||x − c||² = 1 − 2 x·c + ||c||². I due obiettivi
differiscono:

| | K-means euclideo (norma 1) | Spherical k-means |
|---|---|---|
| Centroide | media, norma ≤ 1 | media rinormalizzata a 1 |
| Obiettivo | massimizza Σ_C n_C ‖c_C‖² | massimizza Σ_C n_C ‖c_C‖ |
| Assegnazione | ‖x − c‖² minimo | coseno massimo |

Il quadrato penalizza di più i cluster dispersi. La scelta del k-means euclideo
privilegia la coerenza con il W già usato e il riuso del codice; lo spherical
k-means non è in scikit-learn e resta un'estensione possibile
(vedi [Limiti](05_limiti_e_sviluppi.md)).

**Rispetto al gerarchico.** Il linkage `complete` con distanza coseno non
ottimizza W: unisce i cluster con la minima distanza coseno massima tra i membri.
I due metodi ottimizzano quindi criteri diversi, entrambi espressi in coseni
(vedi il [confronto](../confronto_kmeans_gerarchico/README.md)).

## Nessuna riduzione della dimensione

Il k-means lavora su tutte le 2560 dimensioni. Ridurle prima con la
[PCA](../pca/README.md) (159 componenti per il 90 % della varianza) cambierebbe
i dati di partenza rispetto al gerarchico e renderebbe il confronto meno pulito.

## Inizializzazione e riproducibilità

Come nei macronutrienti: `k-means++`, 50 inizializzazioni per K (si tiene quella
con W minima), `random_state = 42`. L'Excel e il confronto ricalcolano le
partizioni e verificano che coincidano con il CSV. Un W non decrescente tra K − 1
e K indica un ottimo locale ed è segnalato in `avvisi`.

Su Windows con MKL scikit-learn può emettere l'avviso
`KMeans is known to have a memory leak on Windows with MKL`: non influisce sui
risultati e si evita impostando `OMP_NUM_THREADS=1`.

## Nessun grafico 3D

Il k-means dei macronutrienti ha un grafico 3D sui tre nutrienti. Le dimensioni
degli embedding non hanno un significato proprio e le prime tre componenti
principali spiegano solo il 18,5 % della varianza: un grafico 3D mostrerebbe
cluster sovrapposti che non lo sono, quindi non viene prodotto.

---

[Indice del k-means semantico](README.md)
