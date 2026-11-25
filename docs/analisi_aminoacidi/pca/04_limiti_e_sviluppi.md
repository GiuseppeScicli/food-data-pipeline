# Limiti e possibili estensioni

## Limiti

- **Alimenti poco proteici.** Frutta e verdure hanno poche proteine e il loro
  profilo per 100 g di proteine è più incerto. Sono gli alimenti più lontani
  dall'origine: fissano l'estensione negativa di PC1 (pomodori −6,8) e le
  banane da sole determinano PC3 (punteggio 7,3, il secondo è 3,5). Una soglia
  minima di proteine, o una variante senza questi alimenti, ridurrebbe il loro
  peso.
- **Bevande alcoliche escluse.** Dalla versione 2 le 13 bevande alcoliche non
  cotte sono escluse per categoria: le proteine sono in tracce e il profilo non
  è definito. L'esclusione è per categoria, non per contenuto di proteine:
  altri alimenti con proteine molto basse restano.
- **Campione non casuale.** Solo 142 dei 779 alimenti non cotti hanno il
  profilo completo. La riga degli aminoacidi esiste soprattutto per gli
  alimenti proteici (carni, pesce, cereali, legumi, formaggi); frutta e verdura
  sono poco rappresentate. I risultati valgono per questo sottoinsieme.
- **Unità non registrata nel database.** L'unità (g per 100 g di proteine) è
  ricavata dalla sezione del CREA e dall'ordine di grandezza dei valori, non da
  un campo del database.
- **Dati composizionali.** I valori sono quote di un totale (le proteine), ma
  le nove variabili sono solo una parte degli aminoacidi, quindi non sommano a
  100 e il vincolo è debole. Non è stata applicata alcuna trasformazione
  composizionale (per esempio log-rapporti).
- **Tracce a 0,0001.** Il valore è convenzionale, come nei macronutrienti.

## Possibili estensioni

- Soglia minima di proteine (per 100 g di alimento) al posto
  dell'esclusione per categoria, per togliere anche gli altri profili poco
  affidabili.
- Confronto con il punteggio aminoacidico (`Indice Chimico`) e con
  l'aminoacido limitante registrati nel database.
- Trasformazione log-rapporto come analisi di sensibilità.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: nove variabili standardizzate, nessuna imputazione, tracce a 0,0001, bevande alcoliche incluse (154 alimenti). |
| 2 (attuale) | 25 novembre 2026 | Bevande alcoliche escluse per categoria (`CATEGORIE_ESCLUSE`): proteine in tracce, profilo non definito. 142 alimenti; PC1 dal 72,9 % al 36,8 %. |

---

[Indice della PCA](README.md)
