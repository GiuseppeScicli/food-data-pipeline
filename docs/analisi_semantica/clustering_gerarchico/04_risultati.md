# Risultati dell'esecuzione

Esecuzione del 24 novembre 2026: `complete`, distanza coseno, `qwen3-embedding:4b`,
464 chiavi (899 alimenti), K = 2..20. Durata circa 2 minuti per il clustering
(soprattutto i 19 dendrogrammi) e 20 secondi per l'Excel.

## Similarità tra le chiavi

Le 107 416 coppie di chiavi hanno similarità coseno tra 0,505 e 0,959, con
mediana 0,664 e deviazione standard 0,054: le distanze sono **concentrate in un
intervallo stretto**, come atteso per descrizioni scritte con lo stesso schema
(vedi [Limiti](05_limiti_e_sviluppi.md)). Varianza totale T = 0,329.

## Divisioni principali

| K | Distanza coseno | R² = B/T | Divisione (rappresentanti) |
| ---: | ---: | ---: | --- |
| 2 | 0,495 | 0,038 | 266 chiavi (rappr. *Sugo*) e 198 (*Latteria*) |
| 3 | 0,485 | 0,055 | dal cluster 2 si stacca un gruppo di 86 cereali e legumi (*Quinoa*) |
| 4 | 0,479 | 0,107 | dal cluster 1 si stacca la frutta fresca (63, *Pera*); restano 203 chiavi salate (*Salsiccia*) |
| 5 | 0,468 | 0,122 | dai latticini si staccano 44 chiavi di frutta e dolci (*Frutta*) |
| 6 | 0,465 | 0,147 | dal cluster salato si staccano 23 ortaggi (*Carciofo*) |
| 10 | 0,425 | 0,192 | compaiono bevande alcoliche (*Aperitivo a base di vino*) e dolci al cacao (*Gelato al cacao*) |
| 20 | 0,382 | 0,259 | il gruppo salato si divide fra carni (82, *Salsiccia*) e pesci (72, *Razza*); compaiono formaggi molli, succhi, creme |

Le descrizioni dei gruppi (cereali e legumi, frutta, carni, pesci…) sono
indicative: sono ricavate dalla chiave rappresentativa e da una lettura sommaria;
la composizione completa di ogni cluster è nell'[Excel](07_excel.md).

A K = 20 la similarità media dentro i cluster va da 0,707 a 0,797, contro 0,664
di mediana fra tutte le coppie: i cluster sono più omogenei del complesso, ma la
separazione resta moderata (R² = 0,26).

## Lettura

- Le prime divisioni separano grandi famiglie di sapore (salato/umami, lattico e
  dolce, cereali e legumi, frutta) più che categorie merceologiche.
- Il cluster più grande (carni e pesci) si divide tardi: il suo profilo
  ("umami", "sapido", "carnee", "marine") è simile e le descrizioni condividono
  molte parole.
- La varianza intracluster cala lentamente (R² 0,26 a K = 20): non c'è un K con un
  salto netto. I grafici degli indicatori aiutano a scegliere dove fermarsi.
