# Stato di cottura degli alimenti

Individua gli alimenti dell'anagrafica che sono la versione cotta di un alimento
presente anche crudo e, per ciascuno, il codice dell'alimento crudo di riferimento.
Il risultato è un file Excel da controllare, poi caricato nella tabella
`cottura_alimento` da `database/seeds/import_cottura_alimenti.py`; flusso completo in
[Stato di cottura degli alimenti](../docs/database/14_cottura_alimenti.md).

## Colonne

| Colonna | Valori | Significato |
| --- | --- | --- |
| `codice_alimento` | testo | codice CREA, con gli zeri iniziali |
| `nome_alimento`, `categoria` | testo | dall'anagrafica, solo per la lettura |
| `stato_cottura` | 0 / 1 | 1 = versione cotta di un alimento presente anche crudo |
| `codice_alimento_crudo` | testo / vuoto | alimento crudo di riferimento; vuoto se `stato_cottura` = 0 |
| `note` | testo | descrizione del collegamento; l'importazione non la usa |

Un alimento con "cotto" nel nome ma senza controparte cruda nell'anagrafica
(es. "Prosciutto cotto") ha `stato_cottura` = 0. Più alimenti cotti possono riferirsi
allo stesso crudo (es. patate con e senza buccia, bollite).

## Uso

```bash
python -m data_cottura.genera_cottura_alimenti
```

Legge `anagrafica_alimenti` in una transazione di sola lettura e scrive
`data/classificazioni/cottura_alimenti.xlsx`, sostituendolo a ogni esecuzione.
Il file viene sostituito solo a scrittura completata: se è aperto in Excel lo script
si ferma con un errore e la versione precedente resta intatta.

## Regole e correzioni

Le regole sono in [`cottura.py`](cottura.py), nell'ordine:

1. confronto automatico: un alimento con un'indicazione di cottura nel nome
   (`MARCATORI_COTTURA`) è collegato all'alimento che ha lo stesso nome senza le
   indicazioni di cottura o di stato crudo/fresco (`MARCATORI_CRUDO`);
2. `VARIANTI_COTTE`: collegamenti espliciti `{cotto: crudo}` per i nomi che il
   confronto non riconosce; prevalgono sul confronto automatico;
3. `NON_VARIANTI_COTTE`: abbinamenti automatici errati da scartare `{cotto: motivo}`.

**Le correzioni si fanno in `cottura.py`, non nell'Excel**, che viene rigenerato.
Lo script si ferma se un codice è in entrambi gli elenchi, se un alimento è collegato
a sé stesso o se un crudo di riferimento risulta a sua volta cotto.
