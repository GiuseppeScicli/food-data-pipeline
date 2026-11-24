# Metodo

## Distanza coseno

La distanza tra due chiavi è

```text
d(i, j) = 1 − cos(x_i, x_j)
```

compresa tra 0 (stessa direzione) e 2 (direzioni opposte). È la misura naturale
per gli embedding: conta la direzione del vettore, non la sua lunghezza. Gli
scarti di arrotondamento negativi sono portati a zero.

Per vettori di norma 1 vale ||x_i − x_j||² = 2 · d(i, j): la distanza euclidea e
quella coseno ordinano le coppie allo stesso modo, ma hanno scale diverse.

## Linkage

`scipy.cluster.hierarchy.linkage` sulla matrice condensata delle distanze coseno.
Metodi ammessi: `single`, `complete` (default), `average`, `weighted`. `ward`,
`centroid` e `median` sono rifiutati perché definiti solo per la distanza
euclidea.

`complete` è il default per confrontare i risultati con il clustering dei
macronutrienti: due cluster si uniscono alla distanza della loro coppia più
lontana, il che produce gruppi compatti.

## Varianze sui vettori a norma 1

Gli indicatori W (intracluster), B (tra cluster) e T (totale), con la verifica
T = W + B a ogni fusione, sono calcolati dal codice dei macronutrienti sui
vettori a norma 1, cioè con la distanza euclidea dal centroide. Per un vettore di
norma 1:

```text
||x_i − c_k||² = 1 − 2 · x_i · c_k + ||c_k||²
```

quindi una varianza intracluster piccola indica chiavi molto simili al centroide
del loro cluster. Le distanze di fusione, invece, sono distanze coseno: grafici,
CSV ed Excel lo indicano esplicitamente.

## Numerazione e colori

Come nei macronutrienti: leggendo il dendrogramma dall'alto, a ogni K si divide
un solo cluster; il figlio più numeroso conserva numero e colore, l'altro diventa
il cluster K. Le palette sono condivise.
