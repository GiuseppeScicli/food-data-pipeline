# Semantica: clustering gerarchico e k-means delle chiavi

## Metodi

- **Gerarchico complete** sulla **distanza coseno** (1 − similarità), la misura
  naturale per gli embedding perché conta la direzione del vettore, non la
  lunghezza.
- **K-means** euclideo sui vettori a norma 1: per vettori unitari equivale a
  minimizzare la dissimilarità coseno media dentro i cluster. Stessi parametri
  dei macronutrienti (k-means++, 50 avvii, seme 42).
- K da 2 a 65.

## Gerarchico complete: come si divide

| K | R² | Divisione (chiave rappresentativa) |
|---:|---:|---|
| 2 | 0,04 | 266 chiavi (*Sugo*) e 198 (*Latteria*) |
| 3 | 0,06 | 86 cereali e legumi (*Quinoa*) |
| 4 | 0,11 | La frutta fresca (63, *Pera*); restano 203 chiavi salate (*Salsiccia*) |
| 5 | 0,12 | 44 di frutta e dolci (*Frutta*) dai latticini |
| 6 | 0,15 | 23 ortaggi (*Carciofo*) |
| 10 | 0,19 | Bevande alcoliche (*Aperitivo a base di vino*) e dolci al cacao (*Gelato al cacao*) |
| 20 | 0,26 | Il gruppo salato si divide in **carni** (82, *Salsiccia*) e **pesci** (72, *Razza*) |
| 23 | 0,28 | 19 **pesci grassi**, affumicati, marinati o sotto sale (*Acciuga*: aringa, salmone, sgombro, tonno) |
| 38 | 0,36 | 13 chiavi **sapide** di origine diversa (*Bovino*: bresaola, baccalà, salsa di soia, dado) |
| 42 | 0,37 | Formaggi **stagionati** (15, *Cheddar*) contro **freschi o molli** (11) |
| 65 | 0,45 | Il cluster più grande ha 23 chiavi |

## K-means: le partizioni principali

- **K = 2**: 254 (*Mais dolce*: vegetali, cereali, latticini, dolci) e 210
  (*Salsiccia*: carni, pesci, salato/umami).
- **K = 4**: frutta (84), ortaggi (71), resto vegetale/lattico (109), salato
  (205).
- **K = 6**: latticini, cereali e farine, carni e piatti, pesci, frutta,
  ortaggi.
- **K = 20**: gruppi da 9 a 46 chiavi, tra cui primi piatti e sughi, carni
  bianche e selvaggina, pesci grassi, frutta secca, farine, salumi, bevande
  alcoliche, dolci al cacao, **succhi e conserve di pomodoro** (il cluster più
  omogeneo, similarità media 0,839).

Rispetto al gerarchico il k-means ha cluster **più bilanciati** (a K = 20 il più
grande ha 46 chiavi contro 82) e **più compatti** fino a K ≈ 53 (R² 0,297 contro
0,259 a K = 20).

## Interpretazione

1. **Le prime divisioni separano grandi famiglie di sapore**, coerenti e
   riconoscibili: *salato/umami* (carni, pesci, sughi), *lattico e dolce*,
   *cereali e legumi*, *frutta*, *ortaggi*. Entrambi i metodi le trovano.
2. **Alcuni gruppi attraversano le categorie merceologiche, ed è il segnale più
   interessante.**
   - Il gruppo *Bovino* a K = 38 unisce bresaola, baccalà, bottarga, salsa di
     soia, dado da brodo, carne in scatola e paté: alimenti di origine
     diversissima, accomunati da un sapore **sapido e intenso**. Lo stesso
     gruppo, però, contiene anche hummus e spaghetto: il segnale di sapore c'è,
     ma è mescolato a rumore.
   - Il gruppo *Acciuga* a K = 23 riunisce pesci grassi e conservati (aringa,
     salmone, sgombro, anguilla, acciuga, nelle versioni affumicate, marinate o
     sotto sale) separandoli dagli altri pesci.
   - Il gruppo *Pecora* a K = 33 mette insieme funghi e tartufo, pecorino e
     caciotta di pecora, selvaggina e carni bianche: un'area di sapori
     "terrosi" e selvatici che nessuna categoria CREA descrive.

   Qui il raggruppamento segue il **gusto**, non il tipo di prodotto.
3. **Altri gruppi seguono invece la categoria** (carni contro pesci, formaggi
   stagionati contro freschi). Non è necessariamente un difetto, perché il
   sapore dipende anche dal tipo di alimento. Ma il testo contiene anche il
   **nome**, e il modello può raggruppare in parte per "che cosa è" più che per
   "che sapore ha".
4. **Il grande gruppo salato si divide tardi** (carni e pesci solo a K = 20 nel
   gerarchico): le descrizioni condividono molte parole ("umami", "sapido",
   "carneo", "marino") e il modello le percepisce simili.
5. **La separazione è debole in termini numerici.** R² = 0,26 a K = 20 e 0,45 a
   K = 65, senza un K con un salto netto. La similarità media dentro i cluster
   (0,71–0,80 a K = 20) è più alta di quella globale (0,66), ma non di molto.

## Messaggio per la slide

> "Gli embedding separano grandi famiglie di sapore (salato/umami, lattico e
> dolce, cereali, frutta, ortaggi) e, più in profondità, gruppi che uniscono
> alimenti diversi con lo stesso gusto: bresaola, baccalà, salsa di soia e dado."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Le grandi famiglie | Tabella delle divisioni del gerarchico (K = 2–6, 20) | Tabella qui sopra; foglio `Storia` di `data/analysis/semantica/clustering_gerarchico/complete/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Le chiavi rappresentative come etichette |
| Dendrogramma | K = 6 | `data/analysis/semantica/clustering_gerarchico/complete/dendrogrammi/dendrogramma_6_cluster.png` | Distanze di fusione tutte tra 0,3 e 0,5: rami poco separati |
| **Gruppi trasversali (slide chiave)** | Esempi *Bovino*, *Acciuga*, *Pecora* | Fogli `K=38`, `K=23`, `K=33` dello stesso Excel | La prova che il raggruppamento può seguire il gusto oltre la categoria |
| K-means a K = 20 | Elenco dei gruppi | Foglio `K=20` di `data/analysis/semantica/clustering_kmeans/partizioni/composizione_cluster_K2_K65_kmeans.xlsx` | Il cluster dei succhi e conserve di pomodoro (0,839) come esempio di gruppo molto coeso |
| Indicatori | Varianza e distanze | `data/analysis/semantica/clustering_gerarchico/complete/grafici/indicatori_varianza.png`, `.../indicatori_distanze.png`; `data/analysis/semantica/clustering_kmeans/grafici/indicatori_varianza.png` | Curve lisce, nessun gomito |

Fonti: [Risultati del gerarchico semantico](../../analisi_semantica/clustering_gerarchico/04_risultati.md),
[Risultati del k-means semantico](../../analisi_semantica/clustering_kmeans/04_risultati.md).

---

[Indice della semantica](README.md) · Precedente: [PCA](02_pca.md) · Successivo: [Stabilità e qualità](04_stabilita_e_qualita.md)
