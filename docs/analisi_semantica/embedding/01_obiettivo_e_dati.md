# Obiettivo e dati

## Obiettivo

Rappresentare ogni chiave degli alimenti con un vettore che ne descriva il
**sapore**, per poter confrontare le chiavi tra loro (similarità, clustering) e
confrontare i raggruppamenti semantici con quelli sui macronutrienti.

Si calcola **un solo embedding per chiave**, non per alimento: tutti gli alimenti
con la stessa chiave condividono lo stesso vettore.

## Dati

Le chiavi sono lette dal database in una transazione di sola lettura:

| Tabella | Colonne usate |
| --- | --- |
| `chiave` | `id`, `nome`, `descrizione` |
| `chiave_alimento` | conteggio degli alimenti per chiave |

Al 24 novembre 2026: 465 chiavi, 464 con descrizione. Le descrizioni sono lunghe
da 86 a 265 caratteri (media 186) e seguono uno schema comune ("Al palato…
In bocca… Al naso… Il finale…"). 435 descrizioni sono distinte: alcune chiavi
condividono la stessa descrizione (per esempio Corvina, Mormora, Occhiata,
Pagello, Razza e Sarago), e in quel caso solo il nome le distingue.

## Esclusioni

Una chiave è esclusa dall'embedding, e registrata in `errori.json` con il motivo,
quando:

| Motivo | Significato |
| --- | --- |
| `descrizione_assente` | descrizione `NULL` o fatta solo di spazi |
| `nome_non_valido` | nome vuoto |
| `spazi_ai_bordi` | nome o descrizione con spazi iniziali o finali |
| `carattere_non_valido` | presenza del carattere di sostituzione U+FFFD, segno di un problema di codifica |

Una chiave senza descrizione **non** viene embeddata con il solo nome: il suo
vettore non sarebbe confrontabile con quello delle altre. Al 24 novembre 2026
l'unica esclusa è "Dolce verde" (1 alimento), che resta senza vettore: le analisi
successive devono segnalarla, non scartarla in silenzio.

I testi non vengono mai corretti automaticamente (niente `strip`, niente
sostituzioni): un problema si corregge nel database.

Le chiavi senza alimenti collegati restano incluse; il loro numero è nel riepilogo.
