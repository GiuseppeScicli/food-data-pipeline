# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 154
alimenti, nove variabili standardizzate, linkage completo. I valori esatti sono
in `data/analysis/aminoacidi/clustering_gerarchico/complete/`.

## Conteggi

- 900 alimenti in anagrafica, 121 cotti, 779 non cotti.
- 625 esclusi per dati: 588 senza alcun aminoacido, 37 con componenti mancanti.
- 154 usati, di cui 12 bevande alcoliche con sole tracce.
- Varianza totale T = 8,942; scomposizione T = W + B verificata a tutte le 153
  fusioni.

## Varianza spiegata dalle prime partizioni

| K | W | R² | Divisione (lettura dall'alto) |
|---|---|---|---|
| 1 | 8,942 | 0 | |
| 2 | 3,544 | 0,604 | Si staccano le 12 bevande alcoliche (sole tracce) dai 142 altri alimenti. |
| 3 | 3,315 | 0,629 | Si stacca un singolo alimento: banane, fresche. |
| 4 | 2,850 | 0,681 | Si staccano 8 tra frutta e verdure: uva, arance, pomodori, asparagi di bosco, cavolo cappuccio, funghi porcini, peperoni, pesche. |
| 5 | 2,721 | 0,696 | Si stacca un singolo alimento: macadamia. |
| 6 | 2,495 | 0,721 | Si separa un gruppo di 20 alimenti con tutti i legumi (14), più funghi pleurotes, mandorle, bieta, patate, crescenza e crema di nocciole e cacao. |
| 8 | 1,851 | 0,793 | |
| 10 | 1,208 | 0,865 | |

La prima divisione da sola spiega il 60 % della varianza: è l'effetto delle
bevande con profilo costante, descritto in [Limiti](05_limiti_e_sviluppi.md).
Dalla terza in poi le divisioni separano gruppi con un profilo diverso
(frutta e verdure poco proteiche, legumi) e alcuni singoli alimenti estremi.

Gli indicatori per K da 1 a 65 sono nei grafici
`grafici/indicatori_{distanze,varianza,bilanciamento}.png`; le composizioni e
i centroidi di ogni K sono nell'[Excel delle divisioni](07_excel_divisioni.md).

---

[Indice del clustering](README.md)
