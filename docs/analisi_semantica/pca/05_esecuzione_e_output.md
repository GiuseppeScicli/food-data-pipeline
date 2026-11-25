# Esecuzione e output

```bash
python -m analisi.semantica.pca.pca
python -m analisi.semantica.pca.pca --componenti-grafico 40 --componenti-punteggi 20
python -m analisi.semantica.pca.pca --modello <modello> --cartella-output <dir>
```

| Opzione | Default | Effetto |
| --- | --- | --- |
| `--modello` | `qwen3-embedding:4b` | modello degli embedding letti dal database |
| `--componenti-grafico` | 30 | componenti nel grafico della varianza spiegata e nel riepilogo |
| `--componenti-punteggi` | 10 | componenti salvate in `punteggi.csv` |
| `--cartella-output` | `data/analysis/semantica/pca` | cartella dei risultati |

Il database è letto in sola lettura (`SET TRANSACTION READ ONLY`). L'esecuzione
dura pochi secondi.

## Output

| File | Contenuto |
| --- | --- |
| `componenti.csv` | una riga per componente: varianza spiegata, percentuale, percentuale cumulata |
| `punteggi.csv` | una riga per chiave: `id_chiave`, `nome`, `numero_alimenti`, PC1…PCn |
| `errori.json` | chiavi escluse con il motivo |
| `riepilogo.json` | parametri, modello e digest, conteggi, varianza totale, scomposizione verificata, componenti per soglia, cumulata da 1 a 100 componenti, riduzione suggerita, prime N componenti, proiezione 3D, stato |
| `grafici/varianza_spiegata.png` | barre e cumulata delle prime N componenti |
| `grafici/varianza_cumulata.png` | cumulata di tutte le componenti con le soglie |
| `grafici/proiezione_3d_pc1_pc2_pc3.html` | proiezione 3D interattiva (Plotly, funziona offline) delle chiavi su PC1–PC3: nome, alimenti e punteggi al passaggio del mouse; nessuna freccia dei loadings. Per ora un solo colore: sarà colorata per cluster quando sarà scelto K (vedi [Limiti e sviluppi](04_limiti_e_sviluppi.md)). Non creata con meno di tre componenti (`proiezione_3d.creato = false` nel riepilogo) |

`riepilogo.json` è scritto anche in caso di errore: `stato` vale `completato`,
`non_eseguito` (meno di due chiavi, parametri non validi) o `fallito` (errore
durante il calcolo, con il motivo).
