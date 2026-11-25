# Metodo

Indici, calcolo e lettura sono quelli del
[confronto dei minerali](../../analisi_minerali/confronto_complete_ward/02_metodo.md),
con lo stesso codice (`analisi/comune/confronto_linkage/` e
`analisi/macro/clustering/confronto_kmeans_vs_gerarchico/calcolo.py`):

- **ARI** (Adjusted Rand Index): accordo sulle coppie di alimenti, corretto per
  il caso; 1 = partizioni identiche, circa 0 = casuale. Con 142 alimenti le
  coppie sono 10 011.
- **AMI** (Adjusted Mutual Information, media aritmetica): informazione
  condivisa corretta per il caso, stessa scala.
- **Quota concordante**: alimenti nello stesso cluster dopo l'abbinamento uno
  a uno dei cluster (assegnazione ungherese), diviso n; non corretta per il caso.
- **Matrici ARI e AMI**: ogni K di `complete` contro ogni K di `ward`.
- **Abbinamenti**: per ogni coppia di cluster abbinati, alimenti in comune,
  solo in uno dei due, indice di Jaccard; abbinamento debole se Jaccard < 0,2.

Lettura convenzionale di ARI e AMI (non una regola statistica): forte ≥ 0,8;
buono ≥ 0,5; moderato ≥ 0,2; scarso < 0,2.

## Cosa aspettarsi da complete e ward

Il linkage completo tende a staccare per primi gli alimenti lontani da tutti,
Ward a dividere i gruppi grandi in parti più equilibrate. Fino alla
versione 1 c'era in più un gruppo di 12 alimenti identici (le bevande con sole
tracce), che entrambi i metodi separavano per primo: a K = 2 le partizioni
coincidevano per costruzione. Con le bevande escluse questo effetto non c'è
più e l'accordo a K piccoli misura davvero la differenza tra i due metodi.

## Grafico 3D

Con nove variabili la pagina 3D usa i punteggi PC1, PC2 e PC3 della
[PCA degli aminoacidi](../pca/02_metodo.md), ricalcolati sugli stessi alimenti
(36,8 + 17,1 + 12,5 = 66,4 % della varianza). Gli assi sono simmetrici attorno a
zero con la stessa scala. I centroidi sono le medie dei punteggi degli alimenti
di ciascun cluster; al passaggio del mouse si vedono i valori in g per 100 g di
proteine degli alimenti e le medie dei cluster.

---

[Indice del confronto](README.md)
