# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 154
alimenti, nove variabili standardizzate, linkage completo e Ward. I valori
esatti sono in `data/analysis/aminoacidi/clustering_gerarchico/<metodo>/`.

## Conteggi

- 900 alimenti in anagrafica, 121 cotti, 779 non cotti.
- 625 esclusi per dati: 588 senza alcun aminoacido, 37 con componenti mancanti.
- 154 usati, di cui 12 bevande alcoliche con sole tracce.
- Varianza totale T = 8,942; scomposizione T = W + B verificata a tutte le 153
  fusioni.

## Linkage completo: varianza spiegata dalle prime partizioni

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

## Linkage di Ward

Stessi alimenti, stessa varianza totale; scomposizione verificata a tutte le
153 fusioni.

| K | W | R² | Divisione (lettura dall'alto) |
|---|---|---|---|
| 2 | 3,544 | 0,604 | Le stesse 12 bevande alcoliche contro i 142 altri alimenti (partizione identica a complete). |
| 3 | 2,591 | 0,710 | I 142 si dividono in 97 (carni, pesce, legumi) e 45 (cereali, frutta secca, verdure). |
| 4 | 2,292 | 0,744 | Dai 97 si stacca un gruppo di 22 con 14 legumi e 6 formaggi. |
| 5 | 2,030 | 0,773 | Dai 45 si staccano gli stessi 8 tra frutta e verdure che complete separa a K = 4. |
| 6 | 1,794 | 0,799 | Dai 75 di carni e pesce si stacca un gruppo misto di 11 (uova, latte, verdure). |
| 8 | 1,441 | 0,839 | |
| 9 | 1,323 | 0,852 | |

Ward forma subito gruppi grandi e omogenei per tipo di alimento, mentre il
linkage completo stacca prima alimenti singoli (banane, macadamia, uva); per
questo Ward spiega più varianza a K piccoli (R² 0,71 contro 0,63 a K = 3). A
K = 9 i due linkage spiegano la stessa quota (0,852). Il confronto completo è
in [Confronto complete vs ward](../confronto_complete_ward/README.md).

Gli indicatori per K da 1 a 65 sono nei grafici
`grafici/indicatori_{distanze,varianza,bilanciamento}.png`; le composizioni e
i centroidi di ogni K sono nell'[Excel delle divisioni](07_excel_divisioni.md).

---

[Indice del clustering](README.md)
