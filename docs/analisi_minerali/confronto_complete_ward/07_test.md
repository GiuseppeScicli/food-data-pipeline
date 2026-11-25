# Test

```bash
python -m pytest tests/analisi/minerali/clustering/confronto_complete_vs_ward -q
```

Dati sintetici condivisi con i test del clustering
(`tests/analisi/minerali/clustering/conftest.py`).

| Test | Marker | Cosa verifica |
|---|---|---|
| `test_produce_tutti_gli_output_e_verifica_i_csv` | `smoke` | Clustering dei due metodi e confronto in una cartella temporanea: verifiche `coincide`, indici per K nell'intervallo, numerosità, chiavi `cluster_complete`/`cluster_ward`; fogli e titoli dei due Excel con i nomi complete e ward (nessun "k-means"), medie in mg; pagina 3D con i dati incorporati. |
| `test_csv_assenti_sono_segnalati_senza_bloccare` | `smoke` | CSV mancanti: confronto eseguito, verifiche `assente`. |
| `test_partizioni_coincidono_con_le_storie_dei_due_metodi` | `unit` | Le etichette per K corrispondono, cluster per cluster, alle storie delle divisioni di ciascun metodo. |
| `test_dati_pagina_posizioni_e_medie_dei_centroidi` | `unit` | Nella pagina 3D le posizioni dei centroidi sono le medie delle coordinate e le medie in mg sono quelle del cluster; assi simmetrici; errore con meno di tre coordinate. |
| `test_coppia_leggibile_traduce_le_chiavi` | `unit` | Traduzione delle chiavi interne nei nomi dei metodi. |
| `test_metodi_identici_danno_ari_uno` | `unit` | Con le stesse partizioni ARI e AMI valgono 1 a ogni K. |
| `test_k_non_validi_non_eseguono` | `smoke` | K non validi: stato `non_eseguito`. |
| `test_riga_di_comando` | `smoke` | Riga di comando con CSV assenti e messaggio di avviso. |

Il test di regressione `tests/analisi/minerali/clustering/test_chiavi_output_minerali.py`
(marker `regression`) controlla che, dopo il passaggio al modulo comune
`analisi/comune`, PCA, clustering e confronto dei minerali scrivano le stesse
chiavi in `riepilogo.json` ed `errori.json` (`conteggio_per_minerale`,
statistiche con mediana e tracce) e gli stessi testi in Excel e pagina 3D. Le
parti comuni sono provate in `tests/analisi/comune/` (marker `unit`).

---

[Indice del confronto](README.md)
