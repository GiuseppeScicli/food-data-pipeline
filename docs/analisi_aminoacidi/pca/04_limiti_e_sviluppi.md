# Limiti e possibili estensioni

## Limiti

- **Bevande alcoliche con sole tracce.** Le 12 bevande hanno tutte le
  componenti a 0,0001 (0,0002 nelle somme). La scelta di includerle è
  esplicita. Il loro punto comune è lontanissimo dagli altri, quindi
  determinano PC1 (72,9 %) e la prima divisione del dendrogramma, e gonfiano le
  deviazioni standard usate per standardizzare. Per descrivere le differenze
  tra le proteine degli altri alimenti conviene leggere PC2 e PC3, o eseguire
  la variante senza bevande (vedi sotto).
- **Campione non casuale.** Solo 154 dei 779 alimenti non cotti hanno il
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

- Variante **senza le bevande alcoliche** (o senza gli alimenti con sole
  tracce), per avere una PC1 che descriva la qualità delle proteine.
- Confronto con il punteggio aminoacidico (`Indice Chimico`) e con
  l'aminoacido limitante registrati nel database.
- Trasformazione log-rapporto come analisi di sensibilità.

## Storia delle versioni

| Versione | Data | Modifiche |
|---|---|---|
| 1 | 25 novembre 2026 | Prima versione: nove variabili standardizzate, nessuna imputazione, tracce a 0,0001, bevande alcoliche incluse. |

---

[Indice della PCA](README.md)
