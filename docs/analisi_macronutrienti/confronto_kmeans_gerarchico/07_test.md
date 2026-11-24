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
| `test_calcolo_confronto.py` (abbinamenti) | `unit` | Jaccard; coppie, alimenti in comune e solo di un metodo, centroidi su un caso a mano; abbinamento incrociato senza alimenti in comune segnalato come debole; valori di lunghezza diversa rifiutati. |
| `test_excel_abbinamenti.py` | `unit` | Fogli e righe del riepilogo (numerosità, in comune, Jaccard, centroidi, colori dei cluster); blocchi affiancati con lo stesso alimento sulla stessa riga, ordine per stato e nome, colori degli stati; coppia debole evidenziata; nessun file senza abbinamenti. |
| `test_grafici_interattivi_confronto.py` | `unit` | Pagina autonoma (plotly.js incluso, nessuno script esterno), barra laterale, dati JSON incorporati e ricostruibili anche con un nome che contiene un tag di chiusura; coppie per K; assi come nel 3D del k-means; input non validi. |
| `test_grafici_confronto.py` | `unit` | File salvato; due serie (ARI e AMI) con colori diversi e legenda; tacche da 2 al K massimo; asse Y da 0 a 1, esteso sotto lo 0 con indici negativi; input non validi. |
| `test_esecuzione_confronto.py` | `smoke`, `integration`, `unit`, `regression` | Esecuzione completa con CSV di riferimento coincidenti; struttura e valori dei cinque fogli (comprese Matrice AMI, contingenze e metadati); CSV assenti segnalati; Excel degli abbinamenti (riepilogo più un foglio per K) e pagina 3D, con Jaccard 1 a K = 3; CSV k-means o gerarchico diverso → stato `fallito` senza alcun Excel o grafico; K non validi → `non_eseguito`; costanti allineate agli Excel dei due metodi (K = 2..65, `K_MAX_3D` = 16); regressione: pagina 3D limitata a `K_MAX_3D` mentre ARI/AMI arrivano a K massimo, e non scritta se K min lo supera; riga di comando. |

Nessun test si collega a un database: il confronto riceve i dati già caricati.
I test del k-means e del gerarchico restano la rete di sicurezza delle funzioni
riusate.

---

[Indice del confronto](README.md)
