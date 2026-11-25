# Metodo

## Standardizzazione

Prima del clustering ogni variabile è trasformata in
`z = (x − media) / deviazione standard`, con deviazione standard a
denominatore n − 1: è la stessa standardizzazione della
[PCA](../pca/02_metodo.md) (`standardizza_variabili` di
[`analisi/aminoacidi/comune.py`](../../../analisi/aminoacidi/comune.py)).
Medie e deviazioni standard sono salvate in `riepilogo.json`
(`standardizzazione`); i valori standardizzati di ogni alimento sono in
`valori_alimenti.csv`.

Perché: nella distanza euclidea sui valori grezzi la lisina peserebbe il
28,5 % e il triptofano lo 0,5 % (`quota_varianza_non_standardizzata` nelle
statistiche descrittive). Con la standardizzazione ogni variabile contribuisce
allo stesso modo, e moltiplicare una variabile per una costante non cambia la
gerarchia (verificato da un test).

Differenza rispetto ai macronutrienti: lì il clustering è sui grammi, non
standardizzati, perché le tre variabili sono quote dello stesso alimento e la
loro scala ha un significato diretto.

## Distanza e linkage

Distanza euclidea tra i vettori standardizzati e linkage **completo**
(`calcola_linkage` dei macronutrienti, SciPy): la distanza tra due cluster è la
massima distanza tra un loro elemento e l'altro. Il metodo si può cambiare con
`--metodo`; gli output vanno in una cartella per metodo.

Gli alimenti con profilo identico (le 12 bevande con sole tracce) hanno
distanza zero tra loro e si uniscono nelle prime fusioni.

## Indicatori, dendrogrammi, numerazione dei cluster

Uguali al clustering dei macronutrienti e calcolati dallo stesso codice
(`ricostruisci_fusioni_cluster`, `grafici_indicatori`,
`crea_dendrogrammi_colorati`), ma sui valori standardizzati: distanze e varianze
sono in unità di deviazione standard. Vedi [Indicatori](03_indicatori.md).

---

[Indice del clustering](README.md)
