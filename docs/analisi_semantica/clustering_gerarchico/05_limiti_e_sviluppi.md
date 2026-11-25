# Limiti e possibili estensioni

## Limiti

- **Similarità concentrate.** Le descrizioni seguono tutte lo stesso schema, quindi
  le similarità fra chiavi stanno in un intervallo stretto (0,5–0,96) e i cluster
  sono separati in modo moderato. Piccole differenze nel testo possono spostare
  una chiave di cluster.
- **Sapore, non composizione.** I gruppi riflettono le descrizioni del sapore
  scritte a mano: due alimenti nutrizionalmente diversi ma descritti in modo
  simile finiscono insieme.
- **Una chiave, un voto.** Il clustering pesa allo stesso modo una chiave con 17
  alimenti e una con 1; il numero di alimenti è solo informativo.
- **Linkage `complete`.** Sensibile alle coppie più lontane; `average` può dare
  cluster diversi. La scelta di K resta un giudizio: nessun indicatore mostra un
  salto netto.
- **Varianze euclidee.** W, B e T sono calcolate con la distanza euclidea sui
  vettori a norma 1, coerente ma non identica alla distanza coseno usata per le fusioni.

## Possibili estensioni

- Eseguire `average` e confrontare le partizioni (ARI, AMI) con `complete`.
- K-means sugli embedding normalizzati (equivalente a un k-means sferico) e
  confronto con il gerarchico, come per i macronutrienti.
- Confronto con i cluster dei macronutrienti, passando dalle chiavi agli alimenti.
- Rimuovere la parte comune delle descrizioni (o usare un'istruzione per il
  modello) per allargare la scala delle similarità.

## Storia delle versioni

- Versione 1 (24 novembre 2026): distanza coseno, `complete`, K = 2..20,
  `qwen3-embedding:4b`, dendrogrammi con i nomi delle chiavi.
- Versione 2 (25 novembre 2026): K = 2..65 come nel clustering dei
  macronutrienti (65 colori della palette), 64 dendrogrammi e Excel
  `composizione_cluster_K2_K65_gerarchico.xlsx` (il vecchio K2–K20 è stato
  rimosso); legenda dei dendrogrammi su 17 colonne con margine inferiore
  calcolato dalle righe necessarie, per non sovrapporla ai nomi delle chiavi.
  Calcolo invariato: le partizioni fino a K = 20 coincidono con la versione 1.
