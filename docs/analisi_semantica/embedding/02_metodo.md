# Metodo

## Testo inviato al modello

```text
Alimento: {nome}. Sapore: {descrizione}
```

Esempio: `Alimento: Cicoria. Sapore: Al palato il gusto è intensamente amaro. …`

Le etichette `Alimento:` e `Sapore:` separano chiaramente il nome dalla
descrizione, che contiene già virgole, e danno al nome un peso riconoscibile
rispetto all'inizio delle descrizioni, quasi sempre identico. Il template è
salvato in `embedding_metadata.json` e ogni testo inviato è nella colonna
`testo_embedding` del parquet.

**Nessuna istruzione** viene premessa al testo (Qwen3-Embedding accetterebbe il
formato `Instruct: …\nQuery: …`): tutti i testi sono dello stesso tipo e vanno
confrontati tra loro, quindi ricevono lo stesso trattamento.

## Modello

`qwen3-embedding:4b` eseguito in locale con Ollama, scelto al posto dell'API
Gemini usata nel progetto `app_nutrizione`:

- nessuna chiave API, nessuna quota, nessun costo, i testi non escono dal computer;
- modello multilingue con buona resa sull'italiano;
- 2560 dimensioni; con 2,5 GB entra nei 6 GB della GPU (RTX 4050 Laptop).

La richiesta usa `truncate=False`: un testo più lungo del contesto produce un
errore invece di essere tagliato senza avviso. I testi (al massimo circa 300
caratteri) sono molto al di sotto del limite.

Le chiavi sono inviate a lotti di 16 testi (opzione `--dimensione-lotto`).

## Normalizzazione e controlli

Ogni vettore è portato a norma 1 (L2), così il prodotto scalare coincide con la
similarità coseno. Prima di salvare, il modulo verifica che:

- il modello restituisca un vettore per ogni testo inviato;
- tutti i vettori abbiano la stessa dimensione, non nulla;
- nessun valore sia `NaN` o infinito e nessun vettore abbia norma zero.

I vettori sono salvati in `float32`: la precisione è ampiamente sufficiente per
un modello quantizzato a 4 bit e il file è grande la metà.

## Riuso tra un'esecuzione e l'altra

Per ogni chiave si calcola un'**impronta** SHA-256 di testo inviato, nome del
modello e digest della sua versione installata. Se il parquet esiste già, le
chiavi con la stessa impronta riusano il vettore salvato; le altre vengono
calcolate. Quindi:

- modificare la descrizione di una chiave ricalcola solo quella chiave;
- aggiornare il modello (digest diverso) o cambiare il template ricalcola tutto.

Il parquet viene sostituito solo a calcolo completato: un errore o
un'interruzione (Ctrl+C) lasciano intatto quello precedente.

## Riproducibilità

Su GPU i vettori possono differire di pochissimo tra due esecuzioni. Le
differenze non hanno effetti pratici sulla similarità; per questo i test non
confrontano vettori reali in modo esatto.
