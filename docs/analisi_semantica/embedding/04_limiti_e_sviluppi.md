# Limiti e possibili estensioni

## Limiti

- **Somiglianza di sapore, non di alimento.** Le descrizioni hanno tutte la stessa
  struttura, quindi gli embedding tendono a raggruppare per profilo di sapore e
  le similarità coseno saranno alte e poco distanziate. Chiavi con la stessa
  descrizione (per esempio sei pesci bianchi) si distinguono solo per il nome.
- **Descrizioni scritte a mano.** La qualità dei vettori dipende da quella delle
  descrizioni: una descrizione imprecisa produce un vettore impreciso.
- **Chiavi escluse.** Gli alimenti di una chiave senza descrizione restano senza
  vettore finché la descrizione non viene aggiunta.
- **Modello quantizzato.** La versione Ollama del 4b è quantizzata a 4 bit
  (Q4_K_M): leggermente meno precisa del modello originale.
- **Riproducibilità numerica.** Su GPU i vettori possono variare di pochissimo
  tra due esecuzioni.

## Possibili estensioni

- Confrontare `qwen3-embedding:4b` con `qwen3-embedding:0.6b` o con altri
  modelli sulla stessa similarità (correlazione dei ranking dei vicini).
- Matrice di similarità e chiavi più vicine per ogni chiave.
- Clustering degli embedding e confronto con i cluster dei macronutrienti (ARI, AMI).

## Storia delle versioni

- Versione 1 (24 novembre 2026): `qwen3-embedding:4b` via Ollama, template
  `Alimento: {nome}. Sapore: {descrizione}`, nessuna istruzione, vettori L2 in float32.
