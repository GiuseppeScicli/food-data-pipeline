# Obiettivo e dati

## Obiettivo

Individuare gruppi di alimenti con un profilo di aminoacidi essenziali simile,
cioè con proteine di qualità simile, indipendentemente dalla quantità di
proteine.

## Dati

Alimenti, variabili, somme, tracce ed esclusioni sono gli stessi della PCA e
sono descritti in [Obiettivo e dati della PCA](../pca/01_obiettivo_e_dati.md):
le due analisi usano la stessa funzione `carica_aminoacidi`.

In sintesi: 154 alimenti non cotti, di ogni categoria; nove variabili (sette
aminoacidi essenziali, Metionina + Cistina, Fenilalanina + Tirosina); tracce a
0,0001, anche nelle somme; nessuna imputazione.

Differenza rispetto al clustering dei macronutrienti: qui **nessuna categoria è
esclusa**. Le 12 bevande alcoliche, che hanno tutte le componenti in tracce,
sono incluse per scelta esplicita (`categorie_escluse` è vuota in
`riepilogo.json`).

---

[Indice del clustering](README.md)
