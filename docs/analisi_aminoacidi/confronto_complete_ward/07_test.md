# Test

```bash
python -m pytest tests/analisi/aminoacidi/clustering/confronto_complete_vs_ward tests/analisi/comune -q
```

Dati sintetici condivisi con gli altri test degli aminoacidi
(`tests/analisi/aminoacidi/conftest.py`: 14 alimenti, gli ultimi 2 con sole tracce).

| Test | Marker | Cosa verifica |
|---|---|---|
| `test_produce_tutti_gli_output_e_verifica_i_csv` | `smoke` | Clustering dei due metodi e confronto in una cartella temporanea: verifiche `coincide`, indici per K nell'intervallo, numerosità; fogli dei due Excel, metadati con le nove variabili e senza "minerali" o "k-means", colonne delle medie in g/100 g di proteine; pagina 3D con i testi degli aminoacidi e le variabili incorporate. |
| `test_partizioni_coincidono_con_le_storie_dei_due_metodi` | `unit` | Le etichette per K corrispondono, cluster per cluster, alle storie delle divisioni di ciascun metodo. |
| `test_alimenti_con_sole_tracce_restano_insieme_in_entrambi_i_linkage` | `unit` | I due alimenti con profilo identico stanno nello stesso cluster a ogni K, in entrambi i linkage. |
| `test_metodi_identici_danno_ari_uno` | `unit` | Con le stesse partizioni ARI e AMI valgono 1 a ogni K. |
| `test_k_non_validi_non_eseguono` | `smoke` | K oltre alimenti − 1: stato `non_eseguito`. |
| `test_riga_di_comando` | `smoke` | Riga di comando con CSV assenti e messaggio di avviso. |

Le parti comuni a minerali e aminoacidi (testi della pagina 3D, controlli
dell'Excel degli abbinamenti, file degli errori, statistiche descrittive,
standardizzazione) sono provate in `tests/analisi/comune/` (marker `unit`); i
calcoli degli indici dai test del confronto dei macronutrienti.

---

[Indice del confronto](README.md)
