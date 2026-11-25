# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026: `qwen3-embedding:4b`, 464 chiavi (899 alimenti),
K = 1..65 (più K = 66 di supporto), k-means euclideo su vettori a norma 1,
`n_init = 50`, `random_state = 42`, scikit-learn 1.9.1. Le chiavi coincidono con
quelle del gerarchico (`verifica_chiavi_gerarchico`: `coincidono`). Durata 3 min
16 s per il clustering e 2 min 23 s per l'Excel (65 fogli, composizioni verificate
rispetto al CSV). Scomposizione T = W + B verificata a ogni K; scarto relativo
massimo tra W e inerzia di KMeans / n pari a 4,2 · 10⁻¹⁶. Varianza totale T = 0,329.

## Indicatori per K

| K | W | R² = B/T | Chiavi che cambiano cluster | Cluster più grande / più piccolo | Similarità media nei cluster (min–max) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0,301 | 0,088 | 210 | 254 / 210 | 0,677 – 0,724 |
| 3 | 0,291 | 0,118 | 85 | 208 / 84 | 0,683 – 0,724 |
| 4 | 0,282 | 0,143 | 73 | 205 / 71 | 0,698 – 0,725 |
| 5 | 0,275 | 0,166 | 69 | 139 / 68 | 0,698 – 0,756 |
| 6 | 0,268 | 0,186 | 94 | 104 / 52 | 0,711 – 0,740 |
| 10 | 0,252 | 0,233 | 96 | 63 / 32 | 0,714 – 0,773 |
| 20 | 0,231 | 0,297 | 174 | 46 / 9 | 0,727 – 0,839 |
| 30 | 0,217 | 0,340 | 207 | 32 / 7 | 0,716 – 0,831 |
| 40 | 0,205 | 0,378 | 203 | 36 / 3 | 0,743 – 0,895 |
| 50 | 0,195 | 0,407 | 203 | 20 / 3 | 0,740 – 0,884 |
| 65 | 0,179 | 0,456 | 184 | 22 / 1 | 0,743 – 0,937 |

"Chiavi che cambiano cluster" conta le chiavi con un numero diverso rispetto a
K − 1: le partizioni k-means non sono annidate e, oltre K = 20, ogni nuovo K
rimescola fra 150 e 210 chiavi (un terzo-metà del totale). I numeri dei cluster
sono quindi stabili solo per i gruppi più netti.

## Partizioni principali (chiavi rappresentative)

- **K = 2**: 254 chiavi (*Mais dolce*: vegetali, cereali, latticini, dolci) e 210
  (*Salsiccia*: carni, pesci, salato/umami).
- **K = 3**: dal primo gruppo si stacca la frutta (84, *Frutta*).
- **K = 4**: si separano gli ortaggi (71, *Carciofo*); restano 109 chiavi
  (*Mais dolce*) e 205 salate (*Salsiccia*).
- **K = 5**: dal gruppo salato si staccano 68 pesci (*Salmone*).
- **K = 6**: compaiono latticini (70, *Latteria*), cereali e farine (52, *Frumento*),
  carni e piatti (102, *Parmigiana*) e pesci (104, *Stoccafisso*).
- **K = 20**: cluster da 9 a 46 chiavi, fra cui primi piatti e sughi (46, *Pasta al
  ragù*), carni bianche e selvaggina (40, *Pecora*), pesci grassi (34, *Salmone*),
  frutta secca (33, *Nocciola*), farine (32, *Farina*), pesci (30, *Occhiata*),
  latticini (29, *Crema di latte*; 23, *Latteria*), salumi (25, *Salsiccia*),
  bevande alcoliche (16, *Aperitivo a base di vino*), dolci al cacao (15, *Gelato
  al cacao*), succhi e conserve di pomodoro (12, *Succo di pomodoro*, il cluster più
  omogeneo, 0,839).

Le descrizioni sono indicative (chiave rappresentativa e lettura sommaria);
la composizione completa è nell'[Excel](07_excel.md).

## Confronto con il gerarchico a colpo d'occhio

Rispetto al gerarchico `complete`, il k-means produce cluster **più bilanciati**
fin dai primi K (a K = 2: 254/210 contro 266/198; a K = 20 il cluster più grande ha
46 chiavi contro 82) e un **W più basso** fino a K = 53 (R² 0,297 contro 0,259 a
K = 20). Oltre K ≈ 54 il vantaggio scompare e a 9 valori di K il gerarchico ha un W
leggermente minore: vedi la sezione seguente e il
[confronto](../confronto_kmeans_gerarchico/03_risultati.md).

## Avvisi: ottimi locali ad alto K

- **W non decrescente** da K = 62 (0,1825) a K = 63 (0,1832): segnalato in `avvisi`.
- **W maggiore del gerarchico** a K = 54 e da 57 a 64 (scarti tra 0,0001 e 0,0017),
  segnalato dal confronto.

Con 464 punti in 2560 dimensioni e molti cluster piccoli, 50 inizializzazioni
`k-means++` non bastano a trovare sempre la soluzione con W minima. Le partizioni
oltre K ≈ 50 vanno lette con questa cautela (vedi [Limiti](05_limiti_e_sviluppi.md)).

---

[Indice del k-means semantico](README.md)
