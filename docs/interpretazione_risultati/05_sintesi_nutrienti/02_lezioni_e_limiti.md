# Lezioni metodologiche, limiti comuni e sviluppi

## Lezioni metodologiche

Sono i punti che mostrano il *ragionamento* dietro le analisi, utili in un
contesto da curriculum.

1. **La scala è una scelta, non un dettaglio.** Gli stessi dati in grammi e in
   z-score rispondono a domande diverse. In grammi: quali nutrienti contano in
   quantità. In z-score: quali contrasti distinguono gli alimenti. Nei
   micronutrienti lo z-score è obbligato (unità diverse, vitamina A al
   99,97 % della varianza senza standardizzazione).
2. **Un solo algoritmo non basta.** Confrontare due metodi con criteri diversi
   separa i gruppi robusti da quelli che dipendono dall'algoritmo. Senza questo
   passo, i 554 alimenti "acquosi" del complete in grammi sembrerebbero un
   gruppo.
3. **Servono indici corretti per il caso, e più di uno.** La quota concordante
   può arrivare all'80 % con ARI ≈ 0 (minerali). L'ARI da solo penalizza i
   disaccordi sui gruppi grandi; l'AMI li pesa meno. Letti insieme, distinguono
   "gruppi diversi" da "stessi gruppi, ordine diverso".
4. **Le matrici K × K rivelano lo sfasamento.** Il complete arriva agli stessi
   gruppi del k-means con più cluster (in 61 K su 64 nei macronutrienti).
5. **Stabilità ≠ significato.** I macronutrienti in grammi sono stabilissimi a
   K = 2, ma tengono insieme vegetali e pesce. Lo standardizzato è instabile a
   K = 2 per due outlier, ma più sensato dal punto di vista nutrizionale. Vanno
   valutati entrambi i criteri.
6. **Nessun dato inventato.** Analisi dei casi completi ovunque, con una sola
   imputazione dichiarata e motivata (fibra, circa l'1 % della varianza). Le
   esclusioni sono registrate con il motivo.
7. **Riproducibilità.** Lettura del database in sola lettura, seme fisso del
   k-means, controllo T = W + B a ogni fusione, verifica che Excel e confronti
   coincidano con i CSV, `riepilogo.json` per ogni esecuzione.

## Limiti comuni

| Limite | Dove pesa di più | Effetto |
|---|---|---|
| Campioni non casuali (dipendono dalle analisi CREA disponibili) | Aminoacidi, minerali | Risultati validi per il sottoinsieme, non per l'intera anagrafica |
| Valori puntuali medi, senza variabilità tra campioni | Tutte | Nessuna misura di incertezza sui singoli alimenti |
| Distribuzioni asimmetriche senza trasformazione | Vitamine, minerali | Pochi alimenti estremi dominano componenti e prime divisioni |
| Tracce a 0,0001 | Vitamine (molte tracce e zeri) | Tracce e zeri diventano lo stesso punto |
| Contenuto per 100 g, non profilo | Macronutrienti | Gli alimenti acquosi si raggruppano a prescindere dal profilo |
| Nessun K scelto in modo formale; silhouette calcolata solo nella semantica | Tutte | La scelta di K resta interpretativa |
| Coppie di metodi diverse tra aree (k-means/complete contro complete/Ward) | Confronto trasversale | Gli ARI tra aree si confrontano solo come ordine di grandezza |
| Omogeneità per categoria valutata in modo qualitativo | Macronutrienti | Manca un indice di purezza |

## Sviluppi possibili (in ordine di utilità)

1. **Trasformazione logaritmica** (o metodi robusti) per vitamine e minerali,
   per ridurre il peso degli estremi.
2. **Indici di validazione interna** (silhouette, correlazione cofenetica) e
   **stabilità per ricampionamento** (bootstrap) per tutte le aree.
3. **Indice di purezza o entropia per categoria CREA**, per rendere quantitativo
   il confronto di omogeneità.
4. **Macronutrienti in proporzione o in ripartizione energetica**, per eliminare
   l'effetto acqua.
5. **Soglia minima di proteine** negli aminoacidi, per ridurre il peso di frutta
   e verdura poco proteiche.
6. **Confronto tra cluster nutrizionali e cluster semantici** (ARI/AMI):
   previsto dal progetto e non ancora eseguito.

## Materiale per la presentazione

| Slide | Elemento | Note |
|---|---|---|
| "Cosa ho imparato dal metodo" | Le 7 lezioni, ridotte a 4–5 | È la slide che mostra il pensiero critico: scala, due metodi, metriche corrette, stabilità ≠ significato |
| "Limiti" | Tabella dei limiti (4–5 righe) | Dichiararli rafforza la credibilità |
| "Prossimi passi" | Sviluppi 1–4 | Chiudere la parte nutrizionale con una prospettiva |

---

[Indice della sintesi](README.md) · Precedente: [Confronto tra le aree](01_confronto_tra_aree.md)
