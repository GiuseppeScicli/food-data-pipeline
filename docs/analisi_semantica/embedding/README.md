# Embedding delle chiavi degli alimenti

Ogni chiave degli alimenti (tabella `chiave`) ha un nome e una descrizione del
sapore. Questo modulo trasforma il testo `Alimento: {nome}. Sapore: {descrizione}`
in un vettore numerico (embedding) con un modello che gira **in locale** tramite
Ollama, così da poter misurare quanto due chiavi si somigliano per sapore. Gli
alimenti ereditano il vettore della loro chiave tramite `chiave_alimento`.

Il modulo è in [`analisi/semantica/embedding/`](../../../analisi/semantica/embedding/)
e legge il database in sola lettura.

## Stato attuale

- Modello: `qwen3-embedding:4b` (Ollama, quantizzazione Q4_K_M, 2560 dimensioni,
  contesto 40 960 token), installato il 24 novembre 2026.
- Database al 24 novembre 2026: 465 chiavi, 464 con descrizione, 900 alimenti
  collegati. Esclusa "Dolce verde" (descrizione assente, 1 alimento).
- Primo lancio del 24 novembre 2026: 464 chiavi embeddate in 22 s su GPU
  (RTX 4050), stato `completato`.
- Gli embedding si importano nel database (tabella `embedding_chiave`): dopo
  l'importazione **la fonte principale è il database**, il parquet resta l'output
  della generazione. Struttura, importazione e controllo in
  [Embedding delle chiavi nel database](../../database/16_embedding_chiavi.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): chiavi, descrizioni, esclusioni.
2. [Metodo](02_metodo.md): testo, modello, normalizzazione, riuso.
3. [Esecuzione e output](03_esecuzione_e_output.md): prerequisiti, comando,
   avanzamento nel terminale, file prodotti.
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md).
5. [Test](05_test.md).

## Comandi rapidi

```bash
python -m analisi.semantica.embedding.embedding
python -m pytest tests/analisi/semantica -q
```

## Componenti principali

```text
analisi/semantica/embedding/caricamento.py   lettura e validazione delle chiavi
analisi/semantica/embedding/calcolo.py       testo, impronta, normalizzazione, riuso
analisi/semantica/embedding/client.py        client Ollama ed errori
analisi/semantica/embedding/avanzamento.py   riga di avanzamento nel terminale
analisi/semantica/embedding/embedding.py     punto d'ingresso e output
tests/analisi/semantica/embedding/
data/analysis/semantica/
```
