# Indicatori

## Indicatori per K

Sono quelli del k-means dei macronutrienti
([Indicatori](../../analisi_macronutrienti/kmeans/03_indicatori.md)), calcolati
sui vettori a norma 1:

- `varianza_intracluster` (W), `varianza_tra_cluster` (B), `varianza_totale` (T),
  con T = W + B verificata a ogni K, e `r2` = B / T;
- `variazione_assoluta_varianza_intracluster` e `variazione_percentuale_varianza_intracluster`
  definite come nel gerarchico: W(K) − W(K + 1), riferita a W(K + 1);
- `inerzia_kmeans`, `scarto_relativo_inerzia`, `iterazioni_kmeans`;
- `chiavi_che_cambiano_cluster`: chiavi con un numero di cluster diverso da K − 1
  (nel codice condiviso con i macronutrienti si chiama `alimenti_che_cambiano_cluster`;
  nel CSV e negli output semantici è rinominata);
- numerosità e bilanciamento: numero di chiavi per cluster, media, deviazione
  standard, minimo, massimo, coefficiente di variazione, rapporto massimo/minimo;
- `origine_cluster`: per ogni cluster, il cluster di K − 1 da cui proviene in
  prevalenza, le chiavi in comune e la numerosità.

## Indicatori per cluster

Gli stessi dell'Excel del gerarchico semantico
(`indicatori_cluster` di `analisi/semantica/clustering_gerarchico/calcolo.py`):

- **chiavi** e **alimenti** (somma degli alimenti associati alle chiavi del cluster);
- **varianza totale intragruppo** (1/n_k) Σ ||x_i − c_k||² e la sua radice;
- **similarità coseno media** tra le coppie del cluster (vuota per un cluster di una chiave);
- **chiave rappresentativa**: la più simile al centroide, con la sua similarità.

Le 2560 dimensioni non hanno un significato proprio: medie e varianze per
dimensione non sono riportate, e neppure i centroidi.

## Numerazione e colori

Come nei macronutrienti: per ogni K ≥ 2 i cluster sono abbinati uno a uno a quelli
di K − 1 massimizzando le chiavi in comune (assegnazione ungherese); il cluster
rimasto senza abbinamento prende il numero K. Le partizioni k-means **non sono
annidate**: tra K − 1 e K possono spostarsi chiavi tra più cluster. Palette
condivisa con tutti i clustering del progetto.

---

[Indice del k-means semantico](README.md)
