# Obiettivo e dati

## Obiettivo

Individuare gruppi di alimenti con un profilo di aminoacidi essenziali simile,
cioè con proteine di qualità simile, indipendentemente dalla quantità di
proteine.

## Dati

Alimenti, variabili, somme, tracce ed esclusioni sono gli stessi della PCA e
sono descritti in [Obiettivo e dati della PCA](../pca/01_obiettivo_e_dati.md):
le due analisi usano la stessa funzione `carica_aminoacidi`.

In sintesi: 142 alimenti non cotti; nove variabili (sette aminoacidi
essenziali, Metionina + Cistina, Fenilalanina + Tirosina); tracce a 0,0001,
anche nelle somme; nessuna imputazione.

Come nel clustering dei macronutrienti sono escluse le **bevande alcoliche**
(13 alimenti non cotti), qui per un motivo diverso: le proteine sono in tracce
e il profilo per 100 g di proteine non è definito. In `riepilogo.json`
compaiono in `categorie_escluse` e `numero_alimenti_esclusi_per_categoria`.
Fino alla versione 2 erano incluse: le 12 con dati formavano un cluster a sé e
la prima divisione (R² = 0,60).

---

[Indice del clustering](README.md)
