# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026, 484 alimenti, entrambi i metodi.

## Controlli

- T = 483 / 484 × 5 = 4,990 per entrambi i metodi; scarto massimo di
  T = W + B su tutte le 483 fusioni: 6 · 10⁻¹⁵.
- 64 dendrogrammi per metodo (K = 2..65); Excel delle divisioni verificati
  rispetto a `fusioni_clustering.csv` (`coincide`).

## Prime divisioni (lettura dall'alto)

| K | Complete: divisione | R² | Ward: divisione | R² |
|---|---|---|---|---|
| 2 | 484 → 483 + 1 | 0,08 | 484 → 388 + 96 | 0,24 |
| 3 | 483 → 481 + 2 | 0,16 | 96 → 72 + 24 | 0,39 |
| 4 | 481 → 473 + 8 | 0,32 | 72 → 51 + 21 | 0,51 |
| 5 | 473 → 457 + 16 | 0,46 | 51 → 50 + 1 | 0,57 |
| 6 | 16 → 9 + 7 | 0,49 | 388 → 262 + 126 | 0,62 |
| 10 | 449 → 430 + 19 | 0,68 | 21 → 19 + 2 | 0,76 |
| 11 | 430 → 400 + 30 | 0,74 | 9 → 5 + 4 | 0,79 |
| 16 | 357 → 339 + 18 | 0,82 | 33 → 18 + 15 | 0,85 |

Come previsto, il linkage completo stacca per primi gli alimenti estremi e
tiene insieme un grande gruppo fino a K = 16 (339 alimenti); Ward divide subito
la massa in gruppi equilibrati e a parità di K spiega più varianza (R² più alto).

## Complete, K = 5 (medie in mg per 100 g)

| Cluster | Alimenti | Ca | Fe | P | K | Na | Contenuto |
|---|---|---|---|---|---|---|---|
| 1 | 457 | 59 | 1 | 141 | 283 | 254 | tutti gli altri |
| 2 | 1 | 12 | 42 | 250 | 429 | 85 | Milza di bovini |
| 3 | 2 | 70 | 3 | 185 | 580 | 5 660 | Salsa di soia, minestrone liofilizzato |
| 4 | 8 | 1 154 | 1 | 683 | 463 | 463 | formaggi stagionati, latte in polvere |
| 5 | 16 | 125 | 10 | 508 | 1 121 | 199 | tè in foglie, pepe nero, caffè, legumi secchi, frattaglie |

A K = 11 il grande gruppo (400) perde i salumi (19 alimenti, sodio medio
1 963 mg) e un gruppo di 30 alimenti ricchi di potassio (frutta secca, frutta
essiccata, legumi); i formaggi si dividono in stagionati (6) e altri (8).

## Ward, K = 6 (medie in mg per 100 g)

| Cluster | Alimenti | Ca | Fe | P | K | Na | Categorie principali |
|---|---|---|---|---|---|---|---|
| 1 | 262 | 40 | 1 | 63 | 198 | 187 | verdure, frutta, ricette |
| 2 | 50 | 96 | 6 | 362 | 884 | 180 | legumi, frutta secca, frutta essiccata |
| 3 | 24 | 706 | 0 | 494 | 237 | 625 | formaggi (19) |
| 4 | 21 | 18 | 1 | 211 | 603 | 2 315 | salumi (18), salsa di soia, minestrone liofilizzato |
| 5 | 1 | 12 | 42 | 250 | 429 | 85 | Milza di bovini |
| 6 | 126 | 45 | 2 | 217 | 298 | 103 | carni fresche, pesce, cereali |

Ward produce gruppi leggibili per tipo di alimento già a K = 6. Anche con Ward
la milza di bovini (ferro 42 mg, il massimo) resta un cluster da sola.

## Scelta di K

Non è stata fatta. Indicatori e dendrogrammi sono nelle cartelle dei due
metodi; il [confronto complete vs ward](../confronto_complete_ward/03_risultati.md)
indica dove i due metodi concordano.

---

[Indice del clustering](README.md)
