# Limiti e possibili estensioni

## Limiti

- **Distribuzioni molto asimmetriche, nessun logaritmo.** Tutte e cinque le
  vitamine hanno pochi valori altissimi (fegati, olio di fegato di merluzzo,
  germe e crusca di frumento, guava, peperoncini). Lo z-score semplice, scelto
  per coerenza con minerali e aminoacidi, non riduce l'asimmetria: questi
  alimenti fissano la direzione di PC1 e PC2 e gonfiano le deviazioni standard,
  così la maggior parte degli alimenti resta schiacciata vicino all'origine.
  Anche le correlazioni (per esempio riboflavina–Vitamina A RE, 0,66) dipendono
  molto da pochi punti.
- **Tracce e zeri.** La Vitamina A RE è in tracce in 94 alimenti e vale 0 in
  84; la Vitamina C è in tracce in 51 e vale 0 in 198 (mediana 0,0001). Il
  valore delle tracce (0,0001) è convenzionale e, con lo z-score, tracce e
  zeri sono praticamente lo stesso punto.
- **Vitamina A RE calcolata.** È un valore derivato dal CREA (retinolo e
  carotenoidi), non una misura diretta, e somma due fonti con biodisponibilità
  diversa.
- **Unità diverse.** mg per quattro vitamine, µg per la Vitamina A RE. La
  standardizzazione rende il risultato indipendente dalle unità; le unità
  contano solo nella lettura dei valori originali.
- **Campione non casuale.** Sono usati 433 dei 779 alimenti non cotti: 72
  non hanno vitamine nel database e 274 non hanno tutte e cinque le vitamine
  (soprattutto la niacina). I risultati valgono per questo sottoinsieme.
- **Stato di cottura dal database.** Gli alimenti sono "non cotti" secondo
  `cottura_alimento.stato_cottura`; alcuni nomi suggeriscono una preparazione
  (per esempio "Alici al forno"). La classificazione non è stata rivista qui.
- **Poche variabili.** Restano fuori le vitamine con copertura bassa (E, B6,
  B12, D, folati, carotenoidi): la PCA descrive solo una parte del profilo
  vitaminico.

## Possibili estensioni

- Analisi di sensibilità con `log1p` prima dello z-score, o con una
  standardizzazione robusta (mediana e scarto interquartile), per ridurre il
  peso degli alimenti estremi.
- Variante senza frattaglie e olio di fegato di merluzzo, per vedere la
  struttura del resto degli alimenti.
- Variante con la Vitamina E (136 alimenti) o con imputazione dichiarata delle
  vitamine mancanti.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: cinque vitamine standardizzate (tiamina, riboflavina, niacina, Vitamina A RE, Vitamina C), nessuna imputazione, tracce a 0,0001, nessuna categoria esclusa, z-score semplice senza trasformazioni. |

---

[Indice della PCA](README.md)
