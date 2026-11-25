# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 433
alimenti, cinque vitamine standardizzate, linkage completo e Ward. I valori
esatti sono in `data/analysis/vitamine/clustering_gerarchico/<metodo>/`.

## Conteggi

- 900 alimenti in anagrafica, 121 cotti, 779 non cotti.
- 346 esclusi per dati: 72 senza alcuna vitamina, 274 con almeno una delle
  cinque vitamine mancante.
- 433 usati, nessuno con tutte le vitamine in tracce.
- Varianza totale T = 4,988 (= 432 / 433 × 5); scomposizione T = W + B
  verificata a tutte le 432 fusioni, per entrambi i linkage.
- Senza standardizzazione la Vitamina A RE porterebbe il 99,97 % della
  varianza (`quota_varianza_non_standardizzata`).

## Linkage completo

| K | W | R² | Divisione (lettura dall'alto) |
|---|---|---|---|
| 1 | 4,988 | 0 | |
| 2 | 3,451 | 0,308 | Si staccano 5 alimenti: i fegati di bovini, suini, ovini ed equini e l'olio di fegato di merluzzo. |
| 3 | 3,116 | 0,375 | Si staccano germe e crusca di frumento. |
| 4 | 2,387 | 0,521 | Si staccano 12 tra verdure (10) e frutta (2) ricchissime di vitamina C, tra cui guava, peperoncini e ribes (che il linkage completo separa dagli altri 9 a K = 9). |
| 5 | 2,198 | 0,559 | Dai fegati si separa l'olio di fegato di merluzzo. |
| 6 | 2,075 | 0,584 | Si separano germe e crusca di frumento. |
| 7 | 1,804 | 0,638 | Si staccano 9 alimenti ricchi di vitamine B: rene e cuore di bovini, cuore di suino, lievito di birra, latte e uova in polvere, muesli, salsiccia di fegato. |
| 8 | 1,573 | 0,685 | Si staccano 9 alimenti ricchi di tiamina: maiale (bistecca, coscio), prosciutti crudi, farina di soia, macadamia, noci pecan, pistacchi, ketchup. |
| 10 | 1,321 | 0,735 | Si staccano 8 alimenti ricchi di niacina: alici, sarda, tonno, kebab, arachidi tostate. |
| 11 | 0,922 | 0,815 | Dal grande gruppo (388) si stacca un gruppo di 48: carni trasformate, cereali, legumi, frutta secca. |

Fino a K = 10 il linkage completo stacca soltanto gruppi piccoli di alimenti
estremi: il gruppo principale ha ancora 388 alimenti su 433. Solo a K = 11 si
divide il grosso degli alimenti.

## Linkage di Ward

Stessi alimenti, stessa varianza totale.

| K | W | R² | Divisione (lettura dall'alto) |
|---|---|---|---|
| 2 | 3,451 | 0,308 | Gli stessi 5 fegati e olio di fegato di merluzzo (partizione identica a complete). |
| 3 | 2,620 | 0,475 | I 428 si dividono in 294 e 134: il gruppo di 134 contiene carni fresche (33), carni trasformate (29), pesce (21), cereali (15) e frutta secca (9). |
| 4 | 1,926 | 0,614 | Dai 294 si staccano 8 tra peperoni, peperoncini, prezzemolo, guava e ribes (vitamina C). |
| 5 | 1,580 | 0,683 | Dai 134 si stacca un gruppo di 44, soprattutto carni trasformate (21). |
| 6 | 1,389 | 0,722 | Dai 44 si staccano 10 alimenti ricchi di vitamine B (rene, cuori, lievito, latte e uova in polvere, muesli, salsiccia di fegato, bistecca di maiale). |
| 7 | 1,200 | 0,759 | Dai fegati si separa l'olio di fegato di merluzzo. |
| 8 | 1,027 | 0,794 | Si staccano germe e crusca di frumento. |
| 9 | 0,863 | 0,827 | Dai 286 si stacca un gruppo di 32 tra verdure (17) e frutta (11). |
| 12 | 0,564 | 0,887 | |

Entrambi i linkage isolano gli stessi alimenti estremi (fegati, olio di fegato
di merluzzo, germe e crusca, vegetali ricchissimi di vitamina C, alimenti
ricchi di vitamine B), ma Ward divide subito anche il grosso degli alimenti:
carni, pesce e cereali (ricchi di vitamine B) da un lato, frutta, verdure, oli,
dolci e latticini dall'altro. Per questo Ward spiega più varianza a K piccoli
(R² 0,48 contro 0,38 a K = 3; 0,83 contro 0,70 a K = 9). Il confronto completo
è in [Confronto complete vs ward](../confronto_complete_ward/README.md).

Gli indicatori per K da 1 a 65 sono nei grafici
`grafici/indicatori_{distanze,varianza,bilanciamento}.png`; le composizioni e
i centroidi di ogni K sono nell'[Excel delle divisioni](07_excel_divisioni.md).

---

[Indice del clustering](README.md)
