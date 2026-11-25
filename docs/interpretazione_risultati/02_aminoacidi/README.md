# Aminoacidi essenziali: interpretazione dei risultati

## In una frase

Sul profilo dei 9 aminoacidi essenziali (per 100 g di proteine) gli alimenti si
dividono in **proteine animali** e **proteine vegetali**, e tra le vegetali
**legumi** e **cereali** si distinguono per la lisina. Queste famiglie sono
stabili tra i due metodi di clustering da K = 9 (ARI 0,78).

## File

| File | Contenuto |
|---|---|
| [01_pca.md](01_pca.md) | PC1 = ricchezza in essenziali; PC2 = lisina (carne) contro cereali |
| [02_clustering.md](02_clustering.md) | Ward: animale contro vegetale a K = 2; il complete isola i vegetali poco proteici |
| [03_stabilita.md](03_stabilita.md) | ARI ≈ 0 a K = 2, 0,77–0,78 a K = 9–10 |

## Perché solo 142 alimenti

Si usano solo gli alimenti con **tutti e 9** gli essenziali, senza imputazione:
un profilo incompleto non è confrontabile, e inventare un aminoacido
significherebbe inventare la qualità proteica. Il prezzo è un campione piccolo
(142 su 779 non cotti) e **non casuale**: il CREA analizza gli aminoacidi
soprattutto negli alimenti proteici.

## Risultati chiave

1. **PCA**: tre componenti oltre Kaiser (66,4 %). PC1 ordina gli alimenti per
   ricchezza in essenziali (uova, latte, pesce, carni a destra). PC2 ritrova la
   **lisina limitante dei cereali**.
2. **Clustering**: Ward separa subito animale e vegetale. Il complete stacca
   prima banane, macadamia e frutta/verdura poco proteica.
3. **Stabilità**: a K = 9–10 entrambi trovano carni e pesce, uova e latticini,
   legumi, cereali e frutta secca, vegetali. È l'area con l'accordo più alto a K
   fini (fino a 0,85).

## Limiti da dichiarare

- **Campione piccolo e sbilanciato** verso gli alimenti proteici.
- **Alimenti poco proteici**: profili incerti che dominano gli estremi
  (pomodori su PC1, banane su PC3) e le prime divisioni del complete. Una soglia
  minima di proteine ridurrebbe questo effetto (estensione non fatta).
- **Unità ricavata**: nel database l'unità è `Non specificata`; g/100 g di
  proteine è dedotto dalla sezione CREA e dall'ordine di grandezza.
- **Dati composizionali** trattati senza trasformazioni specifiche (log-rapporti).

## Scaletta suggerita (3–4 slide)

1. Perché gli aminoacidi: qualità, non quantità; perimetro di 142 alimenti.
2. PCA: le due scoperte (qualità animale e lisina dei cereali).
3. Clustering Ward: animale contro vegetale, poi legumi contro cereali.
4. Stabilità: picco a K = 9–10.

## Fonti

[Analisi degli aminoacidi essenziali](../../analisi_aminoacidi/README.md)

---

[Indice dell'interpretazione](../README.md) · Precedente: [Macronutrienti](../01_macronutrienti/README.md) · Successivo: [Vitamine](../03_vitamine/README.md)
