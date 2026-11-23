# Obiettivo e dati

## Obiettivo

Riassumere la composizione in macronutrienti degli alimenti in poche direzioni
(le componenti principali). Servono a vedere quali nutrienti differenziano di
più gli alimenti e come si dispongono le categorie. La PCA è descrittiva: non
forma gruppi e non sceglie variabili.

## Unità statistiche

Le osservazioni sono **tutti gli alimenti non cotti**
(`cottura_alimento.stato_cottura = false`), come nel clustering e per le stesse
ragioni: un cotto è una trasformazione del crudo e tenerli entrambi
introdurrebbe una pseudo-replicazione (vedi
[Unità statistiche del clustering](../clustering_gerarchico/01_obiettivo_e_dati.md#unità-statistiche)).
Se un alimento non ha la riga in `cottura_alimento` l'esecuzione si **blocca**.

**Bevande alcoliche incluse.** A differenza del clustering, i 13 alimenti della
categoria `Bevande alcoliche` restano. Tra le variabili c'è l'alcool, che senza
di esse sarebbe diverso da zero per un solo alimento (il babà al rum, 8 g): una
variabile quasi costante, priva di informazione. Con le bevande l'alcool
descrive davvero una parte degli alimenti.

## Variabili

| Variabile (nome nel database) | Unità |
|---|---|
| `Proteine (g)` | g per 100 g di parte edibile |
| `Lipidi (g)` | g per 100 g di parte edibile |
| `Carboidrati disponibili (g)` | g per 100 g di parte edibile |
| `Alcool (g)` | g per 100 g di parte edibile |
| `Fibra totale (g)` | g per 100 g di parte edibile |

L'elenco è `NUTRIENTI_PCA` in `caricamento.py`. Come nel clustering, valori
bassi in tutte le variabili indicano soprattutto alimenti ricchi d'acqua
(**contenuto**, non **profilo**: vedi
[Variabili del clustering](../clustering_gerarchico/01_obiettivo_e_dati.md#variabili)).

## Tracce

Una traccia (`valore_testuale = 'tr'`) vale **0,0001 g**, come nel clustering:
il nutriente è presente ma non quantificabile. Sulla scala dei dati il valore è
indistinguibile da zero. Le tracce **non** sono valori mancanti e non vengono
imputate.

## Dati mancanti e imputazione

La PCA richiede tutti i valori di ogni alimento. Nel database attuale manca
solo la fibra: **24 alimenti non cotti** non hanno la riga del nutriente
(`riga_nutriente_assente`). Sono 12 "Prodotti vari" (cacao, caffè tostato, tè
in foglie, dadi, minestre in scatola…), 10 "Dolci" industriali, la pasta di
mandorle e i vegetali misti surgelati.

**Regola.** Per i nutrienti in `NUTRIENTI_IMPUTABILI` (oggi solo la fibra) un
valore assente, cioè riga mancante o riga senza valore né tracce, **non**
esclude l'alimento. Viene sostituito dalla **mediana dei valori osservati dello
stesso nutriente nella categoria dell'alimento**.

- La mediana è calcolata sui soli valori osservati (tracce comprese, a 0,0001),
  mai sui valori imputati.
- Se una categoria con valori da imputare non ha **nessun** valore osservato,
  l'esecuzione si **blocca** (`MedianaNonCalcolabileError`): non si ripiega
  sulla mediana globale.
- Il riepilogo registra la mediana usata per ogni categoria, quanti valori
  osservati la sostengono e l'elenco dei valori imputati; nel CSV dei punteggi
  e nel biplot gli alimenti imputati sono segnalati.

**Perché per categoria.** La fibra dipende molto dal tipo di alimento (quasi
nulla nei prodotti animali, alta nei legumi e nella frutta secca). La mediana
della categoria è più vicina al valore plausibile di quella globale. La
mediana è preferita alla media perché la fibra è molto asimmetrica, con molti
zeri e pochi valori alti.

**Perché qui si imputa e nel clustering no.** Nel clustering la fibra non è una
variabile. Nella PCA escludere i 24 alimenti toglierebbe in modo non casuale
quasi tutti i prodotti industriali; la fibra pesa comunque poco nella varianza
totale (circa l'1 %), quindi un valore imputato sposta poco il punto
dell'alimento.

**Altri problemi.** Un valore assente di un nutriente non imputabile, un valore
negativo o non finito (anche di fibra) esclude l'alimento. L'esclusione è
registrata in `errori.json` con codice, nome, nutriente, motivo e valore
originale. Nell'esecuzione attuale non ci sono esclusioni.

---

[Indice della PCA](README.md)
