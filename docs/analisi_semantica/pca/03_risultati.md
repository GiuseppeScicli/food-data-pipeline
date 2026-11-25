# Risultati

Esecuzione del 25 novembre 2026, modello `qwen3-embedding:4b` (2560 dimensioni).

| Voce | Valore |
| --- | --- |
| Chiavi utilizzate | 464 (899 alimenti) |
| Chiavi escluse | 1 ("Dolce verde", senza descrizione) |
| Componenti | 464 |
| Varianza totale | 0,330 |
| Scarto della scomposizione | 0 |

## Varianza cumulata

| Componenti | Varianza cumulata |
| --- | --- |
| 1 | 9,9 % |
| 2 | 14,8 % |
| 3 | 18,5 % |
| 5 | 24,6 % |
| 10 | 34,6 % |
| 20 | 47,1 % |
| 30 | 55,5 % |
| 50 | 67,0 % |
| 100 | 81,7 % |

| Soglia | Componenti necessarie |
| --- | --- |
| 80 % | 92 |
| 90 % | 159 |
| 95 % | 226 |

## Lettura

- La varianza è **molto distribuita**: PC1 spiega il 9,9 %, le prime tre meno
  del 19 %. Non esiste un piccolo numero di assi semantici dominanti: al
  contrario dei macronutrienti (89 % con due componenti), una proiezione 2D o 3D
  delle chiavi mostra una parte piccola della loro struttura: la proiezione 3D
  (`grafici/proiezione_3d_pc1_pc2_pc3.html`) rappresenta il 18,5 % della varianza.
- Tuttavia 159 componenti (il 6 % delle 2560 dimensioni) conservano il 90 %
  della varianza: gli embedding si possono ridurre molto perdendo poco, il che
  può rendere più rapido e meno rumoroso un clustering successivo. Il
  riepilogo riporta questa riduzione come indicazione, **non applicata**.
