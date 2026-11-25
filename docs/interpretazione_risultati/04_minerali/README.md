# Minerali: interpretazione dei risultati

## In una frase

Calcio, ferro, fosforo, potassio e sodio descrivono tre aspetti degli alimenti:
**concentrazione minerale**, **calcio contro ferro** e **sale**. Con Ward gli
alimenti si raggruppano per "minerale firma" (formaggi, salumi, legumi e frutta
secca), ma a livello di stabilità sono robusti solo gli estremi e pochi gruppi
ben caratterizzati.

## File

| File | Contenuto |
|---|---|
| [01_pca.md](01_pca.md) | PC1 = contenuto complessivo, PC2 = calcio contro ferro e potassio, PC3 = sodio |
| [02_clustering.md](02_clustering.md) | Ward: gruppi con un minerale firma; il complete isola gli estremi |
| [03_stabilita.md](03_stabilita.md) | Quota ingannevole a K basso; AMI buono e ARI basso fino a K = 33; buono da K ≈ 45 |

## Perché questi cinque minerali

Sono gli unici con valori per la grande maggioranza degli alimenti (dal 4 al
19 % di mancanti). Zinco, magnesio e rame mancano in quasi il 60 % dei casi:
aggiungerli porterebbe il campione da 484 a circa 207 alimenti.

## Risultati chiave

1. **PCA**: tre componenti utili (82,7 %), ciascuna con un significato
   nutrizionale netto. È la PCA dei micronutrienti più leggibile per categoria
   (formaggi su PC2, salumi su PC3).
2. **Clustering**: Ward a K = 6 dà sei gruppi con un'identità chiara. La milza
   di bovino è un caso unico per entrambi i metodi.
3. **Stabilità**: l'esempio migliore del progetto per mostrare perché la quota
   concordante non basta (80 % con ARI ≈ 0). Robusti gli estremi e i salumi.

## Limiti da dichiarare

- **Campione ridotto e non casuale**: 484 su 779. Mancano tutti i fast food e
  parte di dolci, pesce e frutta.
- **Code lunghe** (sodio fino a 5 720 mg con mediana 60): lo z-score non riduce
  l'asimmetria.
- **Il sodio dipende dalla lavorazione** (sale aggiunto): PC3 e il gruppo dei
  salumi descrivono la trasformazione industriale più che l'alimento.
- **Stato di cottura dal database**: tre alimenti con "cotto" nel nome sono
  registrati come non cotti. Oggi nessuno entra nell'analisi, perché sono tutti
  senza minerali.

## Scaletta suggerita (3 slide)

1. Perché cinque minerali e le tre componenti.
2. Ward: i gruppi con un minerale firma (heatmap).
3. Stabilità: la trappola della quota e i gruppi robusti.

## Fonti

[Analisi dei minerali](../../analisi_minerali/README.md)

---

[Indice dell'interpretazione](../README.md) · Precedente: [Vitamine](../03_vitamine/README.md) · Successivo: [Sintesi dei nutrienti](../05_sintesi_nutrienti/README.md)
