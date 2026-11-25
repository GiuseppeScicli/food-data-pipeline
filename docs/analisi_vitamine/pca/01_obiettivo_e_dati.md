# Obiettivo e dati

## Obiettivo

Descrivere come gli alimenti non cotti si differenziano per il contenuto di
cinque vitamine: tre del gruppo B (tiamina, riboflavina, niacina), la vitamina
A espressa come retinolo equivalente e la vitamina C. I valori sono per 100 g
di parte edibile, come pubblicati dal CREA.

Queste regole valgono sia per la PCA sia per il
[clustering gerarchico](../clustering_gerarchico/README.md): entrambe usano
`carica_vitamine` di [`analisi/vitamine/caricamento.py`](../../../analisi/vitamine/caricamento.py).

## Alimenti

- Si usano **tutti gli alimenti non cotti** (`cottura_alimento.stato_cottura = false`),
  di ogni categoria. Se un alimento non ha la riga di cottura l'esecuzione si
  blocca (`DatiNonCoerentiError`).
- **Nessuna categoria è esclusa** a priori, come per minerali e aminoacidi (a
  differenza del clustering dei macronutrienti). Restano quindi anche le 7
  bevande alcoliche e i 17 oli e grassi con dati completi.

## Variabili

Cinque vitamine della tabella `vitamina`, scelte perché sono le uniche con
copertura ampia (vedi sotto). Nel database il nome contiene l'unità:

| Variabile (nome nel database) | Unità |
|---|---|
| `Tiamina (mg)` | mg per 100 g |
| `Riboflavina (mg)` | mg per 100 g |
| `Niacina (mg)` | mg per 100 g |
| `Vitamina A retinolo equivalente (μg)` | µg per 100 g |
| `Vitamina C (mg)` | mg per 100 g |

Il nome della Vitamina A RE nel database usa la lettera greca μ (U+03BC); nei
grafici e negli Excel le etichette con l'unità per 100 g usano il simbolo µ
(`etichetta_per_100g`). Le unità diverse non sono un problema perché le
variabili sono standardizzate ([Metodo](02_metodo.md)).

La Vitamina A retinolo equivalente non è una misura diretta: il CREA la
calcola dal retinolo e dai carotenoidi provitaminici. La si usa così com'è.

### Perché solo queste cinque

Sui 707 alimenti non cotti con la riga in `corpovitamine`, le 22 vitamine del
catalogo hanno coperture molto diverse:

| Vitamina | Alimenti con il valore (su 707) |
|---|---|
| Vitamina C | 680 |
| Vitamina A retinolo equivalente | 556 |
| Tiamina | 552 |
| Riboflavina | 549 |
| Niacina | 500 |
| Vitamina E | 182 |
| Folati | 100 |
| Le altre 15 (B6, B12, D, carotenoidi, tocoferoli, retinolo, …) | da 2 a 58 |

Senza imputazione, aggiungere anche solo la Vitamina E farebbe scendere gli
alimenti utilizzabili da 433 a 136.

## Tracce

`valore_testuale = 'tr'` vale `VALORE_TRACCE = 0,0001`, come in
macronutrienti, minerali e aminoacidi (`_converti` è riusata senza modifiche).
Le tracce sono contate per vitamina (`alimenti_con_tracce_per_vitamina` nel
riepilogo). Sugli alimenti usati:

| Vitamina | Alimenti con tracce | Alimenti con valore 0 |
|---|---|---|
| Tiamina | 11 | 33 |
| Riboflavina | 3 | 30 |
| Niacina | 6 | 33 |
| Vitamina A RE | 94 | 84 |
| Vitamina C | 51 | 198 |

Nessun alimento usato ha tutte e cinque le vitamine in tracce
(`alimenti_solo_tracce` è vuoto).

## Esclusioni

Nessuna imputazione. Un alimento non cotto è escluso, e ogni valore
problematico è registrato in `errori.json` con il motivo, se:

| Motivo | Significato | Alimenti (ultima esecuzione) |
|---|---|---|
| `corpovitamine_assente` | Nessuna riga in `corpovitamine`: nessuna vitamina nel database | 72 |
| `riga_nutriente_assente` | Manca la riga di almeno una delle cinque vitamine | 274 |
| `valore_mancante` | Riga senza valore numerico né tracce | 0 |
| `valore_negativo`, `valore_non_finito` | Valore impossibile | 0 |

I 274 alimenti con vitamine mancanti hanno 698 valori assenti: niacina 207,
riboflavina 158, tiamina 155, Vitamina A RE 151, Vitamina C 27.

## Copertura

| | Alimenti |
|---|---|
| Anagrafica | 900 |
| Cotti, esclusi | 121 |
| Non cotti | 779 |
| Senza vitamine | 72 |
| Con vitamine ma almeno una delle cinque mancante | 274 |
| **Usati** | **433** |

Alimenti usati per categoria: verdure e ortaggi 67, frutta 56, prodotti della
pesca 45, cereali e derivati 38, carni fresche 33, carni trasformate e
conservate 33, ricette italiane 27, formaggi e latticini 20, oli e grassi 17,
dolci 15, prodotti vari 15, frutta secca 13, legumi 13, latte e yogurt 12,
frattaglie 8, alimenti etnici 7, bevande alcoliche 7, uova 7.

---

[Indice della PCA](README.md)
