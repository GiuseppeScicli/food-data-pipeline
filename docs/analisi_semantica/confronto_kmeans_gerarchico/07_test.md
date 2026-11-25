# Test

```bash
python -m pytest tests/analisi/semantica/confronto_kmeans_vs_gerarchico -q
```

Nessun accesso al database: i vettori sono sintetici (fixture `dati_chiavi` in
`tests/analisi/semantica/conftest.py`) e gli output sono scritti in `tmp_path`.
ARI, AMI, quota concordante e abbinamenti sono già verificati dai test del
confronto dei macronutrienti.

| File | Marker | Cosa verifica |
| --- | --- | --- |
| `test_calcolo_confronto_semantico.py` | `unit` | silhouette coseno uguale al calcolo a mano (anche con un cluster di una chiave), alta per gruppi separati, non definita per K = 1 e K = n; W, B, T e R² sui vettori a norma 1; segnale e avviso quando il W del k-means supera quello del gerarchico; K diversi rifiutati; similarità tra centroidi |
| `test_esecuzione_confronto_semantico.py` | `smoke`, `integration`, `unit` | tutti i file prodotti, verifiche con i CSV dei due metodi, indici per K nel riepilogo, fogli dei due Excel (colonne W e silhouette, similarità tra i centroidi, rappresentanti); confronto senza CSV; metodo `average` nei titoli; parametri non validi registrati come `non_eseguito`; CSV k-means diverso con stato `fallito` e nessun Excel; riga di comando con metodo e cartella |
| `test_grafici_confronto_semantico.py` | `unit`, `regression` | grafico della qualità con due pannelli e due serie, dati non validi; titolo del grafico ARI/AMI dei macronutrienti invariato e titolo semantico con il metodo |

Esecuzione del 25 novembre 2026: 24 test superati in 20,4 s (wall-clock).

---

[Indice del confronto](README.md)
