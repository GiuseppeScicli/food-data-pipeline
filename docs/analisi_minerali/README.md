# Analisi dei minerali

Analisi esplorative degli alimenti non cotti dell'anagrafica CREA sui valori
dei minerali (mg per 100 g di parte edibile). Tutte usano gli stessi 484
alimenti e gli stessi cinque minerali standardizzati.

- [PCA su calcio, ferro, fosforo, potassio e sodio](pca/README.md)
- [Clustering gerarchico (complete e ward)](clustering_gerarchico/README.md)
- [Confronto complete vs ward](confronto_complete_ward/README.md)

Le funzioni generiche (scrittura dei JSON e degli errori, statistiche
descrittive, standardizzazione) e l'intero confronto complete vs ward stanno in
[`analisi/comune/`](../../analisi/comune/) e sono condivisi con le
[analisi degli aminoacidi](../analisi_aminoacidi/README.md); gli output dei
minerali sono rimasti identici.

Prima di estendere l'analisi ad altri minerali vedere la
[copertura dei dati](pca/01_obiettivo_e_dati.md#copertura-dei-minerali): oltre
questi cinque mancano i valori per più della metà degli alimenti.
