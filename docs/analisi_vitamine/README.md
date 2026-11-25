# Analisi delle vitamine

Analisi esplorative degli alimenti non cotti dell'anagrafica CREA su cinque
vitamine, per 100 g di parte edibile.

- [PCA su cinque vitamine standardizzate](pca/README.md)
- [Clustering gerarchico su cinque vitamine standardizzate](clustering_gerarchico/README.md), linkage complete e Ward
- [Confronto tra linkage complete e ward](confronto_complete_ward/README.md)

Le analisi usano gli stessi alimenti e le stesse variabili, lette dal
modulo condiviso [`analisi/vitamine/caricamento.py`](../../analisi/vitamine/caricamento.py),
e la stessa standardizzazione. Sono organizzate come quelle dei
[minerali](../analisi_minerali/README.md) e degli
[aminoacidi](../analisi_aminoacidi/README.md) e ne condividono il codice comune
in [`analisi/comune/`](../../analisi/comune/), usato senza modifiche: scrittura
dei JSON e degli errori, statistiche descrittive, standardizzazione e l'intero
confronto complete vs ward. Le regole sui dati sono in
[Obiettivo e dati della PCA](pca/01_obiettivo_e_dati.md).

## Variabili

| Variabile | Unità |
|---|---|
| Tiamina | mg per 100 g |
| Riboflavina | mg per 100 g |
| Niacina | mg per 100 g |
| Vitamina A retinolo equivalente | µg per 100 g |
| Vitamina C | mg per 100 g |

Sono le cinque vitamine con la copertura più ampia; le altre 17 del catalogo
mancano in troppi alimenti per un'analisi senza imputazione.

## Scelte

- Nessuna categoria esclusa, come per minerali e aminoacidi.
- Z-score semplice, senza logaritmo, per coerenza con le altre analisi, anche
  se le distribuzioni sono molto asimmetriche.
- Tracce a 0,0001 e nessuna imputazione.

## Alimenti

900 in anagrafica, 121 cotti esclusi, 779 non cotti, **433 usati**. 346
esclusi per dati: 72 senza alcuna vitamina nel database, 274 con almeno una
delle cinque vitamine mancante.

Prima di leggere i risultati vedere i limiti: le distribuzioni sono molto
asimmetriche e pochi alimenti estremi (fegati, olio di fegato di merluzzo,
germe e crusca di frumento, frutta e verdure ricchissime di vitamina C)
determinano le prime componenti e le prime divisioni del dendrogramma
([limiti della PCA](pca/04_limiti_e_sviluppi.md)).
