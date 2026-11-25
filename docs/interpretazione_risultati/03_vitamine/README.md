# Vitamine: interpretazione dei risultati

## In una frase

Sulle cinque vitamine più rappresentate (B1, B2, B3, A, C) emergono in modo
stabile solo gli **alimenti eccezionali**: fegati e olio di fegato di
merluzzo, germe e crusca di frumento, vegetali ricchissimi di vitamina C. La
massa degli alimenti comuni non forma famiglie stabili (ARI ≤ 0,55 dopo K = 2).

## File

| File | Contenuto |
|---|---|
| [01_pca.md](01_pca.md) | PC1 = fegati (B + A); PC2 = vegetali freschi (C) contro fonti di B1/B3 |
| [02_clustering.md](02_clustering.md) | Entrambi i metodi isolano gli stessi estremi; Ward divide anche la massa |
| [03_stabilita.md](03_stabilita.md) | ARI = 1 a K = 2, poi ≤ 0,55 |

## Perché queste cinque vitamine

Sono le uniche con copertura ampia: aggiungere la vitamina E ridurrebbe il
campione a meno di un terzo (da 433 a 136 alimenti). È un compromesso
dichiarato tra **numero di variabili** e **numero di alimenti**. Il profilo
vitaminico descritto è quindi parziale: mancano E, B6, B12, D e folati.

## Risultati chiave

1. **PCA**: varianza distribuita (41 + 24 + 17 %). PC1 è dominata dai fegati,
   PC2 separa vitamina C e carotenoidi dalle vitamine B di cereali e maiale.
2. **Clustering**: gli stessi alimenti estremi per entrambi i metodi. Il
   complete tiene 388 alimenti su 433 in un gruppo fino a K = 10; Ward divide
   subito carni, pesce e cereali da frutta, verdure, oli e latticini.
3. **Stabilità**: perfetta solo per gli estremi. Il risultato utile è un elenco
   di **super-fonti per vitamina**, più che una classificazione degli alimenti.

## Limiti da dichiarare

- **Asimmetria estrema senza trasformazione logaritmica.** Lo z-score semplice,
  scelto per coerenza con le altre aree, non attenua le code: pochi alimenti
  guidano componenti e prime divisioni. Una trasformazione log è l'estensione
  più promettente.
- **Tracce e zeri** molto frequenti (vitamina C: 198 zeri e 51 tracce su 433):
  dopo lo z-score sono praticamente lo stesso punto.
- **Vitamina A RE calcolata** (retinolo + carotenoidi), non misurata, e somma
  di fonti con biodisponibilità diversa.
- **Campione non casuale** (433 su 779).

## Scaletta suggerita (3 slide)

1. Perché cinque vitamine (copertura) e il problema dell'asimmetria.
2. PCA e clustering: le super-fonti per vitamina.
3. Stabilità: estremi stabili, massa instabile; il limite e l'estensione (log).

## Fonti

[Analisi delle vitamine](../../analisi_vitamine/README.md)

---

[Indice dell'interpretazione](../README.md) · Precedente: [Aminoacidi](../02_aminoacidi/README.md) · Successivo: [Minerali](../04_minerali/README.md)
