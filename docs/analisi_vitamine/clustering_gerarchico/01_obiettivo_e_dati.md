# Obiettivo e dati

## Obiettivo

Individuare gruppi di alimenti con un profilo simile di cinque vitamine
(tiamina, riboflavina, niacina, Vitamina A retinolo equivalente, Vitamina C).

## Dati

Alimenti, variabili, tracce ed esclusioni sono gli stessi della PCA e sono
descritti in [Obiettivo e dati della PCA](../pca/01_obiettivo_e_dati.md): le
due analisi usano la stessa funzione `carica_vitamine`.

In sintesi: 433 alimenti non cotti, di ogni categoria; cinque vitamine (quattro
in mg e la Vitamina A RE in µg per 100 g); tracce a 0,0001; nessuna
imputazione.

Come per minerali e aminoacidi, e a differenza del clustering dei
macronutrienti, **nessuna categoria è esclusa** (`categorie_escluse` è vuota in
`riepilogo.json`): restano anche bevande alcoliche e oli e grassi.

---

[Indice del clustering](README.md)
