# Limiti e possibili estensioni

## Limiti

- **Stessi limiti dei dati del gerarchico semantico**: embedding di un solo modello,
  descrizioni scritte con lo stesso schema e quindi similarità concentrate, una
  chiave esclusa (vedi [Limiti del gerarchico](../clustering_gerarchico/05_limiti_e_sviluppi.md)).
- **Ottimi locali ad alto K**: con 50 inizializzazioni il k-means non trova sempre
  la soluzione con W minima. Succede da K = 62 a 63 (W non decrescente) e, secondo
  il confronto, a K = 54 e da 57 a 64 il gerarchico ha un W più basso.
- **Non è lo spherical k-means**: i centroidi sono medie non rinormalizzate e
  l'obiettivo pesa i cluster dispersi più dello spherical k-means
  (vedi [Metodo](02_metodo.md#metrica-k-means-euclideo-su-vettori-a-norma-1)).
- **Partizioni non annidate**: oltre K = 20 ogni nuovo K sposta fra 150 e 210
  chiavi; la numerazione segue il K precedente, ma lo stesso numero può indicare
  gruppi diversi tra K vicini.
- **Peso uguale per ogni chiave**: una chiave usata da molti alimenti conta quanto
  una usata da uno solo.
- **Dipendenza dalla versione**: a parità di `random_state` i risultati possono
  cambiare con un'altra versione di scikit-learn (esecuzione attuale: 1.9.1).

## Possibili estensioni

- **Ridurre gli ottimi locali**: aumentare `n_init` solo per K alti, oppure usare
  come inizializzazione aggiuntiva i centroidi della partizione gerarchica dello
  stesso K, che garantisce W(k-means) ≤ W(gerarchico).
- **Spherical k-means**, con centroidi rinormalizzati, da confrontare con questo.
- **K-means sulle componenti principali** (159 componenti per il 90 % della
  varianza), per stabilità e tempi.
- **Stabilità** delle partizioni al variare di `random_state`.

## Storia delle versioni

| Versione | Dati | Chiavi usate | Note |
|---|---|---:|---|
| 1 (attuale) | embedding `qwen3-embedding:4b`, 2560 dimensioni, norma 1 | 464 | Prima versione: K = 1..65 per CSV, grafici ed Excel, nessun grafico 3D. |

---

[Indice del k-means semantico](README.md)
