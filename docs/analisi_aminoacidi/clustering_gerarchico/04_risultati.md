# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 142
alimenti, nove variabili standardizzate, linkage completo e Ward, bevande
alcoliche escluse. I valori esatti sono in
`data/analysis/aminoacidi/clustering_gerarchico/<metodo>/`.

## Conteggi

- 900 alimenti in anagrafica, 121 cotti, 779 non cotti.
- 13 bevande alcoliche escluse per categoria (proteine in tracce).
- 624 esclusi per dati: 587 senza alcun aminoacido, 37 con componenti mancanti.
- 142 usati, nessuno con componenti in tracce.
- Varianza totale T = 8,937; scomposizione T = W + B verificata a tutte le 141
  fusioni.

## Linkage completo: varianza spiegata dalle prime partizioni

| K | W | R² | Divisione (lettura dall'alto) |
|---|---|---|---|
| 1 | 8,937 | 0 | |
| 2 | 8,352 | 0,065 | Si stacca un singolo alimento: banane, fresche. |
| 3 | 7,051 | 0,211 | Si staccano 7 tra frutta e verdure: uva, pomodori, pesche, cavolo cappuccio, funghi porcini, asparagi di bosco, peperoni. |
| 4 | 6,664 | 0,254 | Si stacca un singolo alimento: macadamia. |
| 5 | 5,492 | 0,385 | Dal grande gruppo (133) si separano 30 alimenti vegetali: 12 cereali, 10 legumi, 5 tra frutta secca e semi. |
| 6 | 5,028 | 0,437 | Dai 103 si staccano 7 alimenti misti: funghi pleurotes, fagiolini, mandorle, bieta, patate, crescenza, crema di nocciole e cacao. |
| 7 | 4,796 | 0,463 | Dai 7 tra frutta e verdure si stacca l'uva. |
| 8 | 4,058 | 0,546 | Dai 96 si separano 23 tra cereali (7), formaggi (7), frutta secca, legumi e dolci. |
| 9 | 3,383 | 0,621 | Dai 73 di carni e pesce si separano 16 tra uova (5), latte, frattaglie, formaggi e verdure. |
| 10 | 2,974 | 0,667 | I 30 vegetali si dividono in legumi e frutta secca (16) e cereali (14). |

Senza le bevande le prime divisioni del linkage completo staccano alimenti
singoli o piccoli gruppi poco proteici: fino a K = 4 il grande gruppo contiene
ancora 133 alimenti su 142, e solo da K = 5 compaiono gruppi grandi per tipo
di alimento.

## Linkage di Ward

Stessi alimenti, stessa varianza totale; scomposizione verificata a tutte le
141 fusioni.

| K | W | R² | Divisione (lettura dall'alto) |
|---|---|---|---|
| 2 | 6,889 | 0,229 | Carni, pesce, uova e frattaglie (73) contro cereali, legumi, frutta secca, formaggi e vegetali (69). |
| 3 | 5,829 | 0,348 | Dai 69 si staccano 8 tra frutta e verdure poco proteiche: uva, arance, cavolo cappuccio, funghi porcini, asparagi di bosco, peperoni, pomodori, pesche. |
| 4 | 5,138 | 0,425 | Dai 73 si staccano 21 tra uova (5), pesce (5), frattaglie (3), latte e formaggi; restano 52 di carni e pesce. |
| 5 | 4,565 | 0,489 | Si stacca un singolo alimento: banane, fresche. |
| 6 | 4,005 | 0,552 | I 60 vegetali si dividono a metà: legumi (14) con formaggi (6) contro cereali (15) e frutta secca (7). |
| 7 | 3,644 | 0,592 | Dai 30 di legumi e formaggi si staccano fagiolini e macadamia. |
| 8 | 3,325 | 0,628 | I 28 si dividono in 13 legumi e 15 tra formaggi, cereali, dolci e frutta secca. |
| 9 | 3,016 | 0,663 | Dai 30 di cereali e frutta secca si staccano 10 alimenti misti. |
| 10 | 2,779 | 0,689 | Dagli 8 tra frutta e verdure si stacca l'uva. |

Ward forma subito gruppi grandi e omogenei per tipo di alimento (la prima
divisione è proteine animali contro vegetali), mentre il linkage completo
stacca prima alimenti singoli (banane, macadamia); per questo Ward spiega più
varianza a K piccoli (R² 0,35 contro 0,21 a K = 3; 0,55 contro 0,44 a K = 6).
A K = 10 la differenza si riduce (0,689 contro 0,667). Il confronto completo è
in [Confronto complete vs ward](../confronto_complete_ward/README.md).

Gli indicatori per K da 1 a 65 sono nei grafici
`grafici/indicatori_{distanze,varianza,bilanciamento}.png`; le composizioni e
i centroidi di ogni K sono nell'[Excel delle divisioni](07_excel_divisioni.md).

---

[Indice del clustering](README.md)
