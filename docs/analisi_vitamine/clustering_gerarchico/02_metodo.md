# Metodo

## Standardizzazione

Prima del clustering ogni variabile è trasformata in
`z = (x − media) / deviazione standard`, con deviazione standard a
denominatore n − 1: è la stessa standardizzazione della
[PCA](../pca/02_metodo.md) (`standardizza_variabili` di
[`analisi/vitamine/comune.py`](../../../analisi/vitamine/comune.py), che usa
`standardizza_colonne` del modulo comune [`analisi/comune/statistiche.py`](../../../analisi/comune/statistiche.py),
lo stesso di minerali e aminoacidi).
Medie e deviazioni standard sono salvate in `riepilogo.json`
(`standardizzazione`); i valori standardizzati di ogni alimento sono in
`valori_alimenti.csv`.

Perché: le unità sono diverse (mg e µg) e nella distanza euclidea sui valori
grezzi la Vitamina A RE peserebbe quasi da sola (`quota_varianza_non_standardizzata`
nelle statistiche descrittive, vedi [Risultati](04_risultati.md)). Con la standardizzazione ogni variabile contribuisce
allo stesso modo, e moltiplicare una variabile per una costante non cambia la
gerarchia (verificato da un test).

Differenza rispetto ai macronutrienti: lì il clustering è sui grammi, non
standardizzati, perché le tre variabili sono quote dello stesso alimento e la
loro scala ha un significato diretto.

## Distanza e linkage

Distanza euclidea tra i vettori standardizzati, con due linkage (`calcola_linkage`
dei macronutrienti, SciPy), come nel [clustering dei minerali](../../analisi_minerali/clustering_gerarchico/02_metodo.md):

- **complete** (predefinito): la distanza tra due cluster è la massima distanza
  tra un loro elemento e l'altro;
- **ward**: a ogni passo si uniscono i due cluster che fanno crescere meno la
  varianza intragruppo W.

Si sceglie con `--metodo complete|ward`, oppure `--tutti` per entrambi; un
metodo diverso è rifiutato (stato `non_eseguito`). Gli output vanno in una
cartella per metodo. Il confronto tra i due linkage è in
[Confronto complete vs ward](../confronto_complete_ward/README.md).

Gli alimenti con profilo identico (per esempio quelli con tutte e cinque le
vitamine in tracce) hanno distanza zero tra loro e si uniscono nelle prime fusioni.

## Indicatori, dendrogrammi, numerazione dei cluster

Uguali al clustering dei macronutrienti e calcolati dallo stesso codice
(`ricostruisci_fusioni_cluster`, `grafici_indicatori`,
`crea_dendrogrammi_colorati`), ma sui valori standardizzati: distanze e varianze
sono in unità di deviazione standard. Vedi [Indicatori](03_indicatori.md).

---

[Indice del clustering](README.md)
