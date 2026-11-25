# Limiti e possibili estensioni

## Limiti

- **Campione ridotto e non casuale.** Si usano 484 dei 779 alimenti non cotti.
  Gli esclusi non sono distribuiti a caso: mancano tutti i fast food e molti
  dolci (30 esclusi), prodotti della pesca (34) e frutta (34). I risultati
  descrivono gli alimenti con analisi complete dei minerali, non l'intera
  anagrafica.
- **Code lunghe.** Sodio, calcio e ferro hanno distribuzioni molto asimmetriche
  (sodio: mediana 60 mg, massimo 5 720 mg). La standardizzazione non riduce
  l'asimmetria: pochi alimenti molto ricchi determinano l'estensione degli assi
  e influenzano la direzione delle componenti.
- **Tracce.** `tr` vale 0,0001 mg, di fatto zero. Dopo la standardizzazione la
  differenza tra tracce e piccoli valori misurati è trascurabile.
- **Sodio aggiunto.** Il sodio dipende molto dalla lavorazione (sale aggiunto),
  non solo dall'alimento: PC3 separa i prodotti salati più che gruppi naturali.
- **Stato di cottura.** Si usa quello del database, anche dove il nome dice
  "cotto" (vedi [Obiettivo e dati](01_obiettivo_e_dati.md#alimenti)).

## Possibili estensioni

- PCA su `log(x + c)` standardizzato, per ridurre l'effetto delle code lunghe;
  la costante `c` va scelta con attenzione per le tracce.
- Analisi separata su magnesio, zinco e rame per i circa 207 alimenti che li
  hanno tutti.
- Clustering (gerarchico o k-means) sui punteggi delle prime tre componenti,
  come fatto per i macronutrienti.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: Ca, Fe, P, K, Na standardizzati, nessuna imputazione. |

---

[Indice della PCA](README.md)
