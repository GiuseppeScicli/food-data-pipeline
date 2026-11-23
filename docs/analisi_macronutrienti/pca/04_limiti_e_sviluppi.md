# Limiti e possibili estensioni

## Limiti

- **Contenuto, non profilo.** Gli alimenti ricchi d'acqua si concentrano al
  vertice del biplot qualunque sia la ripartizione dei loro nutrienti (vedi
  [Variabili](01_obiettivo_e_dati.md#variabili)).
- **Peso delle variabili.** Senza standardizzazione le componenti seguono la
  varianza dei nutrienti: PC1 e PC2 sono quasi solo carboidrati e lipidi,
  mentre fibra e alcool emergono solo nelle ultime componenti. È una scelta,
  non un difetto (vedi [Nessuna standardizzazione](02_metodo.md#nessuna-standardizzazione)).
- **Imputazione grossolana per alcuni alimenti.** La mediana della categoria è
  zero o quasi per "Dolci" e "Prodotti vari". Per cacao amaro, tè in foglie e
  caffè tostato il valore reale di fibra è molto più alto: la loro fibra è
  sottostimata e la variabilità della fibra è un po' ridotta. L'effetto sul
  piano PC1–PC2 è trascurabile; su PC4 (la componente della fibra) no.
- **Valori puntuali.** Si usa il valore medio CREA; la variabilità tra campioni
  non è considerata.
- **PCA lineare e sensibile agli estremi.** Le componenti massimizzano la
  varianza, quindi alimenti molto estremi (oli, zucchero) pesano molto.
- **Etichette parziali.** Il biplot nomina solo pochi punti estremi; per gli
  altri si usa `punteggi.csv` o il passaggio del mouse nel biplot 3D.
- **Biplot 3D solo interattivo.** Non esiste un'immagine statica del grafico
  3D; il file HTML pesa circa 5 MB perché contiene la libreria Plotly.

## Possibili estensioni

- Biplot statico di PC1–PC3, se serve un'immagine per un documento.
- Imputazione più fine della fibra (per sottocategoria o con alimenti simili),
  o un confronto di sensibilità con l'esclusione dei 24 alimenti.
- PCA sulle proporzioni (profilo) o sulla ripartizione dell'energia, per
  eliminare l'effetto dell'acqua.
- Proiezione dei cluster del [clustering gerarchico](../clustering_gerarchico/README.md)
  sul piano PC1–PC2.

## Storia delle versioni

| Versione | Variabili | Alimenti | Imputazione | Note |
|---|---|---:|---|---|
| 1 | Proteine, Lipidi, Carboidrati disponibili, Alcool, Fibra totale | 779 non cotti, bevande alcoliche comprese | Fibra: mediana della categoria (24 valori) | Prima versione. Grafici: biplot PC1–PC2 e varianza spiegata. |
| 2 (attuale) | Come la versione 1 | Come la versione 1 | Come la versione 1 | Aggiunto il biplot 3D interattivo PC1–PC2–PC3 (Plotly). Risultati numerici invariati. |

---

[Indice della PCA](README.md)
