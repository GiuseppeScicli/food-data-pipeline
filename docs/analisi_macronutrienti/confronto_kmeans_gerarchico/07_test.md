# Test

```bash
python -m pytest tests/analisi/macro/clustering/confronto_kmeans_vs_gerarchico -q
```

I dati sintetici (`conftest.py`) sono 30 alimenti in tre gruppi ben separati: a
K = 3 i due metodi devono trovare gli stessi gruppi (ARI = AMI = 1). Il k-means
nei test usa `n_init = 3` per velocità.

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_confronto.py` | `unit` | Etichette dalle composizioni e rifiuto di partizioni non valide (cluster vuoto, alimento ripetuto, estraneo o mancante); ARI = AMI = quota = 1 con numerazione permutata; ARI = 12/37 e quota = 5/6 su un caso calcolato a mano; contingenza e abbinamento ottimo; coppie non valide; soglie di lettura; numerosità; matrici con K su righe e colonne e diagonale a 1 per partizioni identiche; K diversi o con cluster mancanti rifiutati. |
| `test_grafici_confronto.py` | `unit` | File salvato; due serie (ARI e AMI) con colori diversi e legenda; tacche da 2 a 16; asse Y da 0 a 1, esteso sotto lo 0 con indici negativi; input non validi. |
| `test_esecuzione_confronto.py` | `smoke`, `integration`, `unit` | Esecuzione completa con CSV di riferimento coincidenti; struttura e valori dei cinque fogli (comprese Matrice AMI, contingenze e metadati); CSV assenti segnalati; CSV k-means o gerarchico diverso → stato `fallito` senza Excel né grafico; K non validi → `non_eseguito`; costanti allineate agli Excel dei due metodi; riga di comando. |

Nessun test si collega a un database: il confronto riceve i dati già caricati.
I test del k-means e del gerarchico restano la rete di sicurezza delle funzioni
riusate.

---

[Indice del confronto](README.md)
