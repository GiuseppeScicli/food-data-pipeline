# Excel del confronto e degli abbinamenti

Entrambi i file sono generati dal codice e sovrascritti a ogni esecuzione: non
vanno modificati a mano. La struttura è la stessa del
[confronto dei minerali](../../analisi_minerali/confronto_complete_ward/06_excel.md).

## Excel del confronto

`confronto_complete_ward_K2_K65.xlsx`:

- **ARI e AMI per K**: una riga per K con ARI, AMI, lettura convenzionale,
  quota concordante e numerosità dei cluster di `complete` e di `ward`.
- **Matrice ARI** e **Matrice AMI**: ogni K di `complete` (righe) contro ogni K
  di `ward` (colonne); diagonale con bordo e in grassetto.
- **Contingenze**: una tabella per K, cluster `complete` sulle righe e `ward`
  sulle colonne, con numeri e colori degli Excel delle divisioni.
- **Metadati**: data, commit, K, alimenti, metodi, le nove variabili (voce
  "Variabili"), indici, versione di scikit-learn, esito delle verifiche.

## Excel degli abbinamenti

`abbinamenti_cluster_K2_K65.xlsx`:

- **Riepilogo abbinamenti**: una riga per coppia abbinata con K, cluster dei
  due metodi, numerosità, in comune, solo complete, solo ward, Jaccard, segnale
  di abbinamento debole e **medie in g per 100 g di proteine** delle nove
  variabili per ciascuno dei due cluster (colonne come
  `Media complete Lisina (g/100 g prot.)`).
- **K=2 … K=65**: un blocco per coppia, `complete` a sinistra e `ward` a
  destra; prima gli alimenti in comune, poi quelli solo complete e solo ward,
  con i valori originali.

---

[Indice del confronto](README.md)
