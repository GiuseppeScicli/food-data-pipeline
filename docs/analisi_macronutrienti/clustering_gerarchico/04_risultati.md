# Risultati dell'esecuzione

Esecuzione del 23 novembre 2026 su `nutrizione_db`, metodo `complete`, tre
variabili, bevande alcoliche escluse. Output in
`data/analysis/macronutrienti/clustering_gerarchico/complete/` (ha sostituito la
prima esecuzione a cinque variabili).

## Alimenti

| Voce | Numero |
|---|---:|
| Alimenti in anagrafica | 900 |
| Alimenti cotti esclusi | 121 |
| Alimenti non cotti | 779 |
| Esclusi per categoria (`Bevande alcoliche`) | 13 |
| Esclusi per dati mancanti | 0 |
| **Alimenti usati nel clustering** | **766** |

Nessun alimento è escluso per dati mancanti: proteine, lipidi e carboidrati
disponibili sono presenti per tutti i 766 alimenti. `errori.json` è vuoto.

## Statistiche descrittive (766 alimenti, g per 100 g)

| Nutriente | Media | Dev. std. | Min | Max | Quota della varianza totale | Valori zero | Tracce |
|---|---:|---:|---:|---:|---:|---:|---:|
| Proteine | 11,17 | 10,01 | 0 | 86,5 | 9,6 % | 19 | 2 |
| Lipidi | 11,68 | 19,17 | 0 | 99,9 | 35,2 % | 17 | 23 |
| Carboidrati disponibili | 15,96 | 24,03 | 0 | 104,5 | 55,2 % | 119 | 13 |

Carboidrati e lipidi spiegano insieme il 90 % della varianza totale e quindi
guidano la gerarchia; le proteine ne spiegano il 10 %, come previsto dalla
scelta di non standardizzare (vedi [Nessuna standardizzazione](02_metodo.md#nessuna-standardizzazione)). Il massimo dei carboidrati supera
100 g perché le tabelle CREA li esprimono in equivalenti di monosaccaridi.

## Controllo di coerenza e indicatori

- Varianza totale T = 1045,48 g².
- Scomposizione T = W + B verificata a tutte le 765 fusioni; scarto massimo
  1,4 · 10⁻¹², cioè solo arrotondamento numerico.
- Prodotti il CSV delle fusioni (765 righe), i 3 grafici degli indicatori e 64
  dendrogrammi (K = 2..65).

Indicatori per K da 1 a 13 (R² = B / T; ΔW = aumento di W nella fusione che porta
a K cluster, cioè la riduzione di W passando da K a K + 1):

| K | Distanza di fusione | W | ΔW | R² | Min | Max | CV numerosità |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 144,57 | 1045,48 | 464,28 | 0,00 | 766 | 766 | 0,00 |
| 2 | 131,69 | 581,21 | 225,26 | 0,44 | 116 | 650 | 0,70 |
| 3 | 94,78 | 355,95 | 14,07 | 0,66 | 94 | 556 | 0,83 |
| 4 | 86,01 | 341,88 | 88,08 | 0,67 | 2 | 554 | 1,12 |
| 5 | 67,37 | 253,80 | 11,37 | 0,76 | 2 | 554 | 1,33 |
| 6 | 63,44 | 242,43 | 70,69 | 0,77 | 2 | 554 | 1,52 |
| 7 | 61,78 | 171,75 | 16,58 | 0,84 | 2 | 479 | 1,41 |
| 8 | 49,94 | 155,17 | 4,55 | 0,85 | 2 | 479 | 1,55 |
| 9 | 49,20 | 150,62 | 9,84 | 0,86 | 2 | 479 | 1,67 |
| 10 | 45,24 | 140,78 | 19,52 | 0,87 | 2 | 479 | 1,78 |
| 11 | 41,74 | 121,26 | 7,44 | 0,88 | 2 | 448 | 1,75 |
| 12 | 39,35 | 113,82 | 47,41 | 0,89 | 2 | 448 | 1,85 |
| 13 | 38,20 | 66,41 | 3,47 | 0,94 | 2 | 242 | 1,25 |

Medie dei cluster a K = 6 (g per 100 g, nella numerazione dei dendrogrammi):

| Cluster | Alimenti | Proteine | Lipidi | Carboidrati |
|---:|---:|---:|---:|---:|
| 1 | 554 | 10,0 | 5,9 | 7,8 |
| 2 | 97 | 10,2 | 9,0 | 63,3 |
| 3 | 73 | 24,0 | 37,7 | 1,9 |
| 4 | 2 | 83,3 | 2,1 | 2,8 |
| 5 | 21 | 0,2 | 97,4 | 0,1 |
| 6 | 19 | 4,7 | 1,1 | 84,6 |

Osservazioni descrittive, non una scelta di K:

- i guadagni più netti di omogeneità (ΔW alti) si hanno passando da 1 a 2 e da 2
  a 3 cluster, poi da 4 a 5, da 6 a 7 e da 12 a 13; tra questi passaggi la
  riduzione di W è piccola. In particolare il passaggio da 12 a 13 dimezza quasi
  il cluster più grande (da 448 a 242 alimenti) e porta R² da 0,89 a 0,94;
- a K = 6 i gruppi hanno una lettura immediata: alimenti con tutti i valori
  bassi, ricchi di carboidrati (circa 63 g), ricchi di proteine e grassi,
  grassi quasi puri (circa 97 g di lipidi), zuccheri quasi puri (circa 85 g di
  carboidrati) e un gruppo di 2 alimenti estremi;
- quel gruppo di 2, presente da K = 4, è formato dall'isolato proteico di soia e
  dallo stoccafisso secco (circa 83 g di proteine): il linkage completo li tiene
  separati da tutti gli altri;
- la partizione resta sbilanciata fino a K = 12: un solo cluster contiene più
  della metà degli alimenti (554 a K = 6, 448 a K = 12). Le sue medie sono basse
  per tutti i nutrienti: è l'effetto diluizione dell'acqua descritto in
  [Variabili](01_obiettivo_e_dati.md#variabili).

## Divisioni da K = 2 a 16

Lettura dall'alto (vedi [Indicatori](03_indicatori.md#lettura-dallalto-le-divisioni)); gli stessi dati sono nel foglio `Storia` dell'[Excel delle divisioni](07_excel_divisioni.md).

| K | Cluster diviso (alimenti) | Resta nel cluster | Nuovo cluster K | Distanza | Riduzione di W | R² |
|---:|---|---:|---:|---:|---:|---:|
| 2 | 1 (766) | 650 | 116 | 144,57 | 464,28 | 0,444 |
| 3 | 1 (650) | 556 | 94 | 131,69 | 225,26 | 0,660 |
| 4 | 1 (556) | 554 | 2 | 94,78 | 14,07 | 0,673 |
| 5 | 3 (94) | 73 | 21 | 86,01 | 88,07 | 0,757 |
| 6 | 2 (116) | 97 | 19 | 67,37 | 11,37 | 0,768 |
| 7 | 1 (554) | 479 | 75 | 63,44 | 70,69 | 0,836 |
| 8 | 3 (73) | 50 | 23 | 61,78 | 16,58 | 0,852 |
| 9 | 7 (75) | 71 | 4 | 49,94 | 4,55 | 0,856 |
| 10 | 2 (97) | 82 | 15 | 49,20 | 9,84 | 0,865 |
| 11 | 1 (479) | 448 | 31 | 45,24 | 19,52 | 0,884 |
| 12 | 2 (82) | 70 | 12 | 41,74 | 7,44 | 0,891 |
| 13 | 1 (448) | 242 | 206 | 39,35 | 47,41 | 0,936 |
| 14 | 8 (23) | 16 | 7 | 38,20 | 3,47 | 0,940 |
| 15 | 7 (71) | 40 | 31 | 37,16 | 7,21 | 0,947 |
| 16 | 3 (50) | 48 | 2 | 36,92 | 1,77 | 0,948 |

Le riduzioni di W maggiori si hanno a K = 2, 3, 5, 7 e 13; tranne quella a K = 5,
riguardano tutte il grande cluster 1 (alimenti con valori bassi di tutti i
nutrienti). Alcune divisioni,
invece, staccano solo pochi alimenti estremi con un guadagno di omogeneità
piccolo: a K = 4 (2 alimenti), K = 9 (4) e K = 16 (2).

---

[Indice del clustering gerarchico](README.md)
