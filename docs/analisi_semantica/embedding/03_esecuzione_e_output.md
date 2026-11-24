# Esecuzione e output

## Prerequisiti

1. Ollama installato e avviato (l'applicazione Ollama di Windows avvia il server
   su `http://localhost:11434`).
2. Modello scaricato:

   ```bash
   ollama pull qwen3-embedding:4b
   ```

3. Pacchetti Python `ollama` e `pyarrow` (in `requirements.txt`).
4. `DATABASE_URL` configurata in `.env` (lettura in sola lettura).

## Comando

Dalla radice del repository:

```bash
python -m analisi.semantica.embedding.embedding
```

| Opzione | Default | Significato |
| --- | --- | --- |
| `--modello` | `qwen3-embedding:4b` | modello Ollama |
| `--host` | `http://localhost:11434` | server Ollama |
| `--dimensione-lotto` | `16` | testi per richiesta |
| `--cartella-output` | `data/analysis/semantica` | cartella dei risultati |

## Avanzamento nel terminale

Prima del calcolo compare il piano, poi una riga che si aggiorna a ogni lotto:

```text
Chiavi nel database: 465 | escluse: 1 | riusate: 0 | da calcolare: 464 | modello: qwen3-embedding:4b
Embedding chiavi: 160/464 (34,5%) | mancano 304 | trascorsi 12 s | stima residua ~23 s
```

La stima residua è proporzionale al tempo medio dei lotti già elaborati. Le
chiavi riusate non entrano nel totale da calcolare. Se l'output è reindirizzato
su file viene scritta una riga per lotto invece di aggiornare la stessa.

## File prodotti

In `data/analysis/semantica/`:

| File | Contenuto |
| --- | --- |
| `embedding_chiavi.parquet` | una riga per chiave: `id_chiave`, `nome`, `descrizione`, `numero_alimenti`, `testo_embedding`, `impronta`, `embedding` (`list<float32>`, norma 1) |
| `embedding_metadata.json` | modello, digest, fornitore, dimensione, tipo dei valori, normalizzazione, template, numero di chiavi, colonne |
| `errori.json` | chiavi escluse con motivo e numero di alimenti |
| `riepilogo.json` | stato (`completato`, `fallito`, `interrotto`, `non_eseguito`), conteggi (valide, calcolate, riusate, escluse, senza alimenti), secondi di calcolo, percorsi |

`riepilogo.json` ed `errori.json` vengono scritti anche quando l'esecuzione
fallisce. Tutti i file sono scritti in modo atomico (file temporaneo e poi
sostituzione).

Il parquet va poi importato nel database, che diventa la fonte principale:

```bash
python -m database.seeds.import_embedding_chiavi --dry-run
python -m database.seeds.import_embedding_chiavi
python -m database.checks.verifica_embedding_chiavi
```

Per collegare gli embedding agli alimenti si unisce `embedding_chiave` a
`chiave_alimento` su `id_chiave`. Dettagli in
[Embedding delle chiavi nel database](../../database/16_embedding_chiavi.md).

## Errori frequenti

| Messaggio | Causa e rimedio |
| --- | --- |
| `Ollama non risponde su http://localhost:11434` | avviare l'applicazione Ollama oppure `ollama serve` |
| `Modello '…' non installato: ollama pull …` | eseguire il comando indicato |
| `Nessuna chiave con descrizione da embeddare.` | nessuna chiave valida nel database |
