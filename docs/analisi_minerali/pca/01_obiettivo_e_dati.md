# Obiettivo e dati

## Obiettivo

Riassumere in poche componenti come variano insieme cinque minerali negli
alimenti non cotti e vedere quali alimenti e categorie si distinguono (per
esempio formaggi ricchi di calcio, frattaglie e legumi ricchi di ferro, salumi
ricchi di sodio).

## Alimenti

- Tutti gli alimenti non cotti (`cottura_alimento.stato_cottura = false`), come
  nella PCA dei macronutrienti: 779 su 900. Nessuna categoria è esclusa per
  scelta.
- Se un alimento non ha la riga in `cottura_alimento` l'esecuzione si blocca
  (oggi tutti l'hanno).
- Lo stato di cottura è quello del database: tre alimenti con "cotto" nel nome
  sono registrati come non cotti (`004305` Fagiolini a corallo, cotti, bolliti;
  `006596` Topinambur, cotto, bollito; `905010` Minestrone, cotto). Oggi nessuno
  dei tre entra nella PCA, perché sono tutti senza minerali.

## Variabili

Calcio, Ferro, Fosforo, Potassio e Sodio, in mg per 100 g di parte edibile
(tabelle `minerale`, `valore_minerale`, `corpominerale`). Per ogni coppia
alimento–minerale nel database c'è una sola tecnica, quindi non ci sono valori
in conflitto.

### Copertura dei minerali

Sui 673 alimenti non cotti con un corpominerale (al 25 novembre 2026):

| Minerale | Alimenti con il valore | Mancanti |
|---|---|---|
| Calcio | 646 | 4 % |
| Ferro | 630 | 6 % |
| Fosforo | 610 | 9 % |
| Potassio | 547 | 19 % |
| Sodio | 547 | 19 % |
| Zinco | 292 | 57 % |
| Magnesio | 276 | 59 % |
| Rame | 274 | 59 % |
| Selenio | 177 | 74 % |
| Manganese | 67 | 90 % |
| Cromo, Cloro, Nickel | 8, 5, 1 | ~99 % |

I cinque minerali scelti sono quelli con copertura sufficiente. Aggiungere
magnesio, zinco e rame dimezzerebbe il campione (circa 207 alimenti) e lo
sbilancerebbe verso gli alimenti analizzati in modo più completo.

## Tracce

Il valore testuale `tr` vale `VALORE_TRACCE = 0.0001`, la stessa costante della
PCA dei macronutrienti (`analisi.macro.clustering.gerarchico.caricamento`). Una
traccia non è un dato mancante e non esclude l'alimento. Tra gli alimenti usati
le tracce sono: Calcio 6, Ferro 8, Potassio 16, Sodio 20, Fosforo 0.

## Esclusioni (nessuna imputazione)

Un alimento non cotto è escluso, e registrato in `errori.json` con il motivo, se:

| Motivo | Significato | Alimenti (ultima esecuzione) |
|---|---|---|
| `corpominerale_assente` | Nessuna riga in `corpominerale`: nessun minerale nel database. | 106 |
| `riga_nutriente_assente` | Manca la riga di almeno uno dei cinque minerali. | 189 |
| `valore_mancante` | La riga c'è ma non ha né valore né `tr`. | 0 |
| `valore_negativo`, `valore_non_finito` | Valore non valido. | 0 |

Il codice `riga_nutriente_assente` è lo stesso della PCA dei macronutrienti,
per uniformità tra le analisi. I valori mancanti per minerale sono: Sodio 126,
Potassio 126, Fosforo 63, Ferro 43, Calcio 27.

Non si imputa perché i mancanti non sono pochi e concentrati su una variabile,
come la fibra nei macronutrienti: riguardano soprattutto sodio e potassio, che
spesso mancano insieme. Un'imputazione per mediana di categoria avvicinerebbe
artificialmente gli alimenti al centro della loro categoria.

---

[Indice della PCA](README.md)
