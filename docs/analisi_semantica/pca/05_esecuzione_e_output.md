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
| `riepilogo.json` | parametri, modello e digest, conteggi, varianza totale, scomposizione verificata, componenti per soglia, cumulata da 1 a 100 componenti, riduzione suggerita, prime N componenti, stato |
| `grafici/varianza_spiegata.png` | barre e cumulata delle prime N componenti |
| `grafici/varianza_cumulata.png` | cumulata di tutte le componenti con le soglie |

`riepilogo.json` è scritto anche in caso di errore: `stato` vale `completato`,
`non_eseguito` (meno di due chiavi, parametri non validi) o `fallito` (errore
durante il calcolo, con il motivo).
