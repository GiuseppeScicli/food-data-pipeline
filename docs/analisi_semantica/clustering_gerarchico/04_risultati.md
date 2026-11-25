# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026: `complete`, distanza coseno, `qwen3-embedding:4b`,
464 chiavi (899 alimenti), K = 2..65. Durata 158 s per il clustering
(soprattutto i 64 dendrogrammi) e 17 s per l'Excel (65 fogli, composizioni
verificate rispetto al CSV). Le partizioni fino a K = 20 sono identiche a quelle
dell'esecuzione del 24 novembre (stessi dati e stesso metodo).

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
| 23 | 0,376 | 0,283 | dalle carni (82) si stacca 19 pesci grassi, spesso affumicati, marinati o sotto sale (*Acciuga*: aringa, salmone, sgombro, tonno) |
| 33 | 0,356 | 0,336 | il gruppo dei pesci (72) si divide in 45 pesci (*Occhiata*) e 27 chiavi di carni bianche, selvaggina, funghi e prodotti di pecora (*Pecora*) |
| 35 | 0,353 | 0,344 | 5 dolci da forno (*Crostata alla marmellata*) si separano da merendine e latte condensato |
| 38 | 0,344 | 0,356 | dalle carni si stacca un gruppo eterogeneo di 13 chiavi sapide (*Bovino*: bresaola, baccalà, salsa di soia, dado) |
| 39 | 0,341 | 0,359 | primo cluster di una sola chiave: *Fichi d'India* esce dalla frutta fresca |
| 42 | 0,337 | 0,372 | i formaggi si dividono fra stagionati (15, *Cheddar*) e freschi o molli (11, *Formaggio molle*) |
| 49 | 0,328 | 0,401 | dalle carni si staccano 15 primi piatti e sughi (*Pasta al ragù*: carbonara, pesto, ravioli) |
| 56 | 0,320 | 0,426 | dai pesci si staccano 13 pesci bianchi e d'acqua dolce (*Merluzzo*) |
| 62 | 0,311 | 0,446 | i pesci restanti si dividono fra molluschi, crostacei e pesci di scoglio (18, *Seppia*) e altri pesci (14, *Razza*) |
| 65 | 0,308 | 0,454 | ultima divisione: *Kebab* e un'altra chiave escono dal cluster delle carni (restano 23 chiavi) |

Le descrizioni dei gruppi (cereali e legumi, frutta, carni, pesci…) sono
indicative: sono ricavate dalla chiave rappresentativa e da una lettura sommaria
(per esempio il gruppo di *Pecora* a K = 33 nasce dentro il cluster dei pesci);
la composizione completa di ogni cluster è nell'[Excel](07_excel.md).

A K = 20 la similarità media dentro i cluster va da 0,707 a 0,797, contro 0,664
di mediana fra tutte le coppie: i cluster sono più omogenei del complesso, ma la
separazione resta moderata (R² = 0,26). A K = 65 va da 0,704 a 0,869 (cluster di
almeno due chiavi), il cluster più grande ha 23 chiavi, c'è un solo cluster di
una chiave (*Fichi d'India*) e R² sale a 0,45.

Oltre K = 20 le divisioni riguardano soprattutto i due grandi gruppi salati
(carni e pesci), che si frammentano per tipo di prodotto; gli altri gruppi
perdono per lo più 2–5 chiavi alla volta.

## Lettura

- Le prime divisioni separano grandi famiglie di sapore (salato/umami, lattico e
  dolce, cereali e legumi, frutta) più che categorie merceologiche.
- Il cluster più grande (carni e pesci) si divide tardi: il suo profilo
  ("umami", "sapido", "carnee", "marine") è simile e le descrizioni condividono
  molte parole.
- La varianza intracluster cala lentamente (R² 0,26 a K = 20, 0,45 a K = 65): non
  c'è un K con un salto netto. Le variazioni più marcate della distanza di fusione
  sono a K = 6, 8, 13 e 34; oltre K = 35 le variazioni sono piccole (in media
  0,38 %, al massimo 1,1 %). I grafici degli indicatori aiutano a scegliere dove fermarsi.
