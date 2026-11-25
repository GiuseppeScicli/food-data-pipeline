# Obiettivo e dati

## Obiettivo

Raggruppare le chiavi degli alimenti in base al loro embedding (nome + descrizione
del sapore) con il **k-means**, come alternativa al
[clustering gerarchico semantico](../clustering_gerarchico/README.md), e
produrre partizioni da K = 1 a K = 65 confrontabili con quelle del gerarchico
(stesse chiavi, stesso W, stessi K, stessi colori). Il confronto tra i due metodi
è un'analisi separata: [Confronto k-means vs gerarchico](../confronto_kmeans_gerarchico/README.md).

## Dati

Gli stessi del gerarchico semantico, letti con la stessa funzione
(`carica_embedding_chiavi` di `analisi/semantica/clustering_gerarchico/caricamento.py`)
in sola lettura dalle tabelle `chiave`, `embedding_chiave` e `chiave_alimento`:

- una riga per chiave con embedding del modello scelto (default `qwen3-embedding:4b`,
  2560 dimensioni), ordinate per nome;
- vettori rinormalizzati a norma 1 in float64;
- chiavi senza embedding escluse con il motivo (oggi solo "Dolce verde", senza
  descrizione); embedding incoerenti con il catalogo **bloccano** l'esecuzione
  (vedi [Obiettivo e dati del gerarchico](../clustering_gerarchico/01_obiettivo_e_dati.md)).

Prima di calcolare, lo script verifica che le chiavi coincidano con quelle della
partizione in un cluster di `fusioni_clustering.csv` del gerarchico (`complete`).
Se il file manca il controllo è segnalato come `csv_gerarchico_assente`; se le
chiavi differiscono l'esecuzione si blocca (`ChiaviDiverseDalGerarchicoError`):
prima di confrontare i due metodi va rieseguito il gerarchico o verificato il
database.

---

[Indice del k-means semantico](README.md)
