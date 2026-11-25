# Analisi degli aminoacidi essenziali

Analisi esplorative degli alimenti non cotti dell'anagrafica CREA sul profilo
degli aminoacidi essenziali, in g per 100 g di proteine.

- [PCA su nove variabili standardizzate](pca/README.md)
- [Clustering gerarchico su nove variabili standardizzate](clustering_gerarchico/README.md), linkage complete e Ward
- [Confronto tra linkage complete e ward](confronto_complete_ward/README.md)

Le analisi usano gli stessi alimenti e le stesse variabili, lette dal
modulo condiviso [`analisi/aminoacidi/caricamento.py`](../../analisi/aminoacidi/caricamento.py),
e la stessa standardizzazione. Sono organizzate come quelle dei
[minerali](../analisi_minerali/README.md) e ne condividono il codice comune in
[`analisi/comune/`](../../analisi/comune/): scrittura dei JSON e degli errori,
statistiche descrittive (con mediana e tracce per variabile), standardizzazione
e l'intero confronto complete vs ward. Le regole sui dati sono in
[Obiettivo e dati della PCA](pca/01_obiettivo_e_dati.md).

## Variabili

| Variabile | Componenti nel database |
|---|---|
| Istidina | Istidina |
| Isoleucina | Isoleucina |
| Leucina | Leucina |
| Lisina | Lisina |
| Treonina | Treonina |
| Triptofano | Triptofano |
| Valina | Valina |
| Metionina + Cistina | Metionina, Cistina (sommate) |
| Fenilalanina + Tirosina | Fenilalanina, Tirosina (sommate) |

## Alimenti

900 in anagrafica, 121 cotti esclusi, 779 non cotti, **154 usati**: 142 con
tutte le undici componenti numeriche e 12 bevande alcoliche con tutte le
componenti in tracce. 625 esclusi per dati: 588 senza alcun aminoacido nel
database, 37 con almeno una componente mancante.

Prima di leggere i risultati vedere i limiti: il campione non è casuale (la
riga degli aminoacidi esiste soprattutto per gli alimenti proteici) e le 12
bevande con sole tracce determinano la prima componente e la prima divisione
del dendrogramma ([limiti della PCA](pca/04_limiti_e_sviluppi.md)).
