# Semantica: interpretazione dei risultati

## La domanda

**Si possono raggruppare gli alimenti per sapore** partendo dalle descrizioni
testuali del gusto, trasformate in vettori da un modello linguistico?

## In una frase

Sì, in parte: emergono **grandi famiglie di sapore stabili** e alcuni **gruppi
di gusto che attraversano le categorie**, ma i gruppi sono sovrapposti
(silhouette ≤ 0,15) e moderatamente stabili (ARI 0,25–0,49). Il sapore appare
come un continuum con aree dense, non come categorie nette.

## File

| File | Contenuto |
|---|---|
| [01_dati_ed_embedding.md](01_dati_ed_embedding.md) | Chiavi, descrizioni, modello `qwen3-embedding:4b`, similarità concentrate |
| [02_pca.md](02_pca.md) | Nessun asse dominante (PC1 9,9 %), 159 componenti per il 90 % |
| [03_clustering.md](03_clustering.md) | Grandi famiglie di sapore e gruppi trasversali (*Bovino*, *Acciuga*, *Pecora*) |
| [04_stabilita_e_qualita.md](04_stabilita_e_qualita.md) | ARI moderato, AMI buono, silhouette bassa |
| [05_conclusione.md](05_conclusione.md) | **Risposta alla domanda**, cause, sviluppi |

## Differenze rispetto alle analisi nutrizionali

| | Analisi nutrizionali | Semantica |
|---|---|---|
| Dato | Misure di laboratorio CREA | Descrizioni del sapore scritte a mano |
| Unità statistica | Alimento | Chiave (gruppo di alimenti affini) |
| Dimensioni | 3–9 variabili | 2560 dimensioni |
| Distanza | Euclidea | Coseno |
| Metodi confrontati | k-means/complete o complete/Ward | k-means/complete |
| Indice di qualità interna | Non calcolato | Silhouette coseno |

## Limiti da dichiarare

- **Sapore descritto, non misurato**: dipende dalla qualità e dalla coerenza
  delle descrizioni.
- **Schema fisso delle descrizioni e nome nel testo**: entrambi influenzano la
  somiglianza oltre il sapore.
- **Una chiave, un voto**: una chiave con 17 alimenti pesa come una con 1.
- **Modello quantizzato a 4 bit** e piccole variazioni numeriche su GPU tra
  esecuzioni.
- **Ottimi locali del k-means ad alto K** (K = 54 e 57–64).
- **Confronto con i cluster nutrizionali non ancora eseguito.**

## Scaletta suggerita (4–5 slide)

1. La domanda e l'idea: dal testo al vettore.
2. La struttura: nessun asse dominante (PCA) e similarità concentrate.
3. I gruppi: grandi famiglie e gruppi trasversali.
4. Quanto sono solidi: ARI/AMI e silhouette.
5. La risposta: sì, in parte; perché, e come migliorare.

## Fonti

[Analisi semantica](../../analisi_semantica/README.md)

---

[Indice dell'interpretazione](../README.md) · Precedente: [Sintesi dei nutrienti](../05_sintesi_nutrienti/README.md)
