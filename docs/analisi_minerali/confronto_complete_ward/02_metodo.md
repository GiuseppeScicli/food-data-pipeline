# Metodo

Gli indici e il loro calcolo sono gli stessi del
[confronto k-means vs gerarchico dei macronutrienti](../../analisi_macronutrienti/confronto_kmeans_gerarchico/02_metodo.md),
con lo stesso codice (`analisi/macro/clustering/confronto_kmeans_vs_gerarchico/calcolo.py`):

- **ARI** (Adjusted Rand Index): accordo sulle coppie di alimenti, corretto per
  il caso; 1 = partizioni identiche, circa 0 = casuale. Con 484 alimenti le
  coppie sono 116 886.
- **AMI** (Adjusted Mutual Information, media aritmetica): informazione
  condivisa corretta per il caso, stessa scala.
- **Quota concordante**: alimenti nello stesso cluster dopo l'abbinamento uno
  a uno dei cluster (assegnazione ungherese sulla tabella di contingenza),
  diviso n; non corretta per il caso.
- **Matrici ARI e AMI**: ogni K di `complete` contro ogni K di `ward`, per
  vedere se le partizioni si somigliano di più a K diversi.
- **Abbinamenti**: per ogni coppia di cluster abbinati, alimenti in comune,
  solo in uno dei due, indice di Jaccard (in comune / unione); abbinamento
  debole se Jaccard < 0,2.

Lettura convenzionale di ARI e AMI (non una regola statistica): forte ≥ 0,8;
buono ≥ 0,5; moderato ≥ 0,2; scarso < 0,2.

## Cosa aspettarsi da complete e ward

Il linkage completo, letto dall'alto, tende a staccare per primi i pochi
alimenti molto lontani da tutti (cluster di uno o due alimenti) lasciando un
grande gruppo; Ward tende a dividere il grande gruppo in parti più equilibrate.
Per questo l'ARI, dominato dai cluster grandi, può essere basso anche quando i
gruppi piccoli coincidono; l'AMI è meno sensibile a questo squilibrio.

## Grafico 3D

Con cinque minerali non si possono usare i valori come assi: la pagina 3D usa
i punteggi PC1, PC2 e PC3 della [PCA dei minerali](../pca/02_metodo.md),
ricalcolati sugli stessi alimenti (82,7 % della varianza). Gli assi sono
simmetrici attorno a zero con la stessa scala. I centroidi sono le medie dei
punteggi degli alimenti di ciascun cluster; al passaggio del mouse si vedono i
valori in mg degli alimenti e le medie in mg dei cluster.

---

[Indice del confronto](README.md)
