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

900 in anagrafica, 121 cotti esclusi, 779 non cotti, 13 bevande alcoliche
escluse per categoria, **142 usati**, tutti con le undici componenti numeriche.
624 esclusi per dati: 587 senza alcun aminoacido nel database, 37 con almeno
una componente mancante.

Le bevande alcoliche sono escluse dalla versione 2: hanno le proteine in
tracce, quindi il loro profilo per 100 g di proteine non è definito. Nella
versione 1 entravano con tutte le componenti a 0,0001 e determinavano da sole
la prima componente e la prima divisione del dendrogramma.

Prima di leggere i risultati vedere i limiti: il campione non è casuale (la
riga degli aminoacidi esiste soprattutto per gli alimenti proteici) e gli
alimenti poco proteici (frutta e verdure) hanno profili più variabili e pesano
molto sulle prime componenti ([limiti della PCA](pca/04_limiti_e_sviluppi.md)).
