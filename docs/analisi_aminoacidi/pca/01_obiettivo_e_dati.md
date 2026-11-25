# Obiettivo e dati

## Obiettivo

Descrivere le differenze tra alimenti nella **qualità delle proteine**, cioè
nella composizione in aminoacidi essenziali, indipendentemente da quante
proteine contengono: i valori del CREA sono espressi per 100 g di proteine, non
per 100 g di alimento.

Queste regole valgono sia per la PCA sia per il
[clustering gerarchico](../clustering_gerarchico/README.md): entrambe usano
`carica_aminoacidi` di [`analisi/aminoacidi/caricamento.py`](../../../analisi/aminoacidi/caricamento.py).

## Alimenti

- Si usano gli **alimenti non cotti** (`cottura_alimento.stato_cottura = false`).
  Se un alimento non ha la riga di cottura l'esecuzione si blocca
  (`DatiNonCoerentiError`).
- Sono escluse le categorie in `CATEGORIE_ESCLUSE`, cioè le **bevande
  alcoliche** (13 alimenti non cotti). Le loro proteine sono in tracce, quindi
  un profilo "per 100 g di proteine" non è definito: il CREA riporta tutte le
  componenti come `tr`, che con `VALORE_TRACCE` diventerebbero un profilo
  costante vicino a zero, lontanissimo da ogni altro alimento. Nella versione 1
  le 12 bevande con dati determinavano da sole PC1 (72,9 %) e la prima
  divisione del dendrogramma. Gli esclusi per categoria sono contati a parte
  (`numero_alimenti_esclusi_per_categoria` nel riepilogo), non sono errori di
  dati. Se una categoria indicata non esiste nell'anagrafica l'esecuzione si
  blocca.

## Variabili

Nove variabili, costruite da undici aminoacidi della tabella `aminoacido`:

| Variabile | Componenti |
|---|---|
| Istidina, Isoleucina, Leucina, Lisina, Treonina, Triptofano, Valina | l'aminoacido omonimo |
| Metionina + Cistina | Metionina + Cistina |
| Fenilalanina + Tirosina | Fenilalanina + Tirosina |

Le due somme seguono la convenzione nutrizionale degli aminoacidi solforati e
aromatici: la cistina e la tirosina possono sostituire in parte metionina e
fenilalanina, quindi si valutano insieme.

Non sono usati gli aminoacidi non essenziali (acido aspartico, acido
glutammico, alanina, arginina, glicina, prolina, serina), né le righe
`Aminoacido limitante` (testuale) e `Indice Chimico`.

### Unità

Nel database l'unità degli aminoacidi è `Non specificata` e i CSV sorgente
lasciano vuoto il campo. La sezione delle tabelle del CREA è indicata come
"Aminoacidi (% di proteine)", quindi i valori sono **g per 100 g di proteine**;
l'ordine di grandezza è coerente (leucina media 7,3, triptofano 1,0). La
standardizzazione rende comunque il risultato indipendente dall'unità.

## Tracce

`valore_testuale = 'tr'` vale `VALORE_TRACCE = 0,0001`, come nei
macronutrienti (`_converti` è riusata senza modifiche). Le tracce entrano anche
nelle somme: prima ogni traccia è sostituita con 0,0001, poi si somma
(Metionina 1,8 + Cistina `tr` = 1,8001).

Le tracce sono contate in due modi, entrambi nel riepilogo:

- per componente (`alimenti_con_tracce_per_aminoacido`): quanti alimenti usati
  hanno quell'aminoacido del database in tracce;
- per variabile (`alimenti_con_tracce` nelle statistiche descrittive): per una
  somma conta l'alimento con **almeno una** delle due componenti in tracce,
  perché il suo valore contiene 0,0001.

Con le bevande alcoliche escluse, nell'ultima esecuzione nessun alimento usato
ha componenti in tracce. Gli alimenti con **tutte** le componenti in tracce
(profilo costante) sarebbero comunque elencati in `riepilogo.json`
(`alimenti_solo_tracce`).

## Esclusioni

Nessuna imputazione. Un alimento non cotto è escluso, e ogni valore
problematico è registrato in `errori.json` con il motivo, se:

| Motivo | Significato | Alimenti (ultima esecuzione) |
|---|---|---|
| `corpoaminoacidi_assente` | Nessuna riga in `corpoaminoacidi`: nessun aminoacido nel database | 587 |
| `riga_nutriente_assente` | Manca la riga di una delle undici componenti | 37 |
| `valore_mancante` | Riga senza valore numerico né tracce | 0 |
| `valore_negativo`, `valore_non_finito` | Valore impossibile | 0 |

I 37 alimenti con componenti mancanti hanno 54 valori assenti: lisina 16,
cistina 12, triptofano 10, istidina 8, tirosina 5, metionina 3.

## Copertura

| | Alimenti |
|---|---|
| Anagrafica | 900 |
| Cotti, esclusi | 121 |
| Non cotti | 779 |
| Bevande alcoliche, escluse per categoria | 13 |
| Senza aminoacidi | 587 |
| Con aminoacidi ma componenti mancanti | 37 |
| **Usati** | **142** |

Alimenti usati per categoria: carni fresche 36, cereali e derivati 19, legumi
14, prodotti della pesca 13, formaggi e latticini 11,
verdure e ortaggi 11, frutta secca a guscio e semi oleaginosi 10, carni
trasformate e conservate 9, uova 5, frutta 4, frattaglie 3, latte e yogurt 3,
dolci 3, prodotti vari 1.

---

[Indice della PCA](README.md)
