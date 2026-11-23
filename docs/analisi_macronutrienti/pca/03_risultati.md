# Risultati dell'esecuzione

Esecuzione del 23 novembre 2026 sul database operativo (lettura in sola
lettura). I file sono in `data/analysis/macronutrienti/pca/`.

## Conteggi

| Voce | Valore |
|---|---:|
| Alimenti in anagrafica | 900 |
| Cotti esclusi | 121 |
| Alimenti usati (non cotti, bevande alcoliche comprese) | 779 |
| Esclusi per dati | 0 |
| Valori di fibra imputati | 24 |

## Peso delle variabili

Quota della varianza totale (1 057,8 g², denominatore n − 1) dovuta a ciascun
nutriente, dopo l'imputazione:

| Nutriente | Media (g) | Dev. standard (g) | Quota della varianza |
|---|---:|---:|---:|
| Carboidrati disponibili | 15,8 | 23,9 | 54,0 % |
| Lipidi | 11,5 | 19,1 | 34,4 % |
| Proteine | 11,0 | 10,0 | 9,5 % |
| Fibra totale | 1,9 | 3,7 | 1,3 % |
| Alcool | 0,3 | 2,7 | 0,7 % |

## Varianza spiegata e loadings

| Componente | Varianza spiegata | Cumulata | Proteine | Lipidi | Carboidrati | Alcool | Fibra |
|---|---:|---:|---:|---:|---:|---:|---:|
| PC1 | 56,7 % | 56,7 % | −0,10 | −0,29 | **0,95** | 0,00 | 0,06 |
| PC2 | 32,5 % | 89,2 % | 0,02 | **0,96** | 0,29 | −0,01 | 0,01 |
| PC3 | 9,0 % | 98,2 % | **0,99** | −0,05 | 0,09 | −0,04 | 0,00 |
| PC4 | 1,1 % | 99,3 % | 0,00 | 0,00 | −0,06 | −0,11 | **0,99** |
| PC5 | 0,7 % | 100,0 % | 0,04 | 0,01 | 0,00 | **0,99** | 0,11 |

Senza standardizzazione ogni componente corrisponde quasi a un solo nutriente,
in ordine di varianza: **PC1 ≈ carboidrati** (con un lieve contrasto con i
lipidi), **PC2 ≈ lipidi**, **PC3 ≈ proteine**, **PC4 ≈ fibra**,
**PC5 ≈ alcool**. Le prime due componenti descrivono l'89 % della varianza; con
le proteine si arriva al 98 %. Fibra e alcool restano quasi del tutto fuori dal
piano PC1–PC2: nel biplot le loro frecce sono brevissime.

## Lettura del biplot

Il biplot ha la forma di una **V**:

- **verso destra** (carboidrati): cereali e derivati (media PC1 ≈ 48) e dolci
  (≈ 36), fino a zucchero, caramelle, fecola e frutta disidratata;
- **verso l'alto a sinistra** (lipidi): oli e grassi (PC2 ≈ 76), poi frutta
  secca, margarine e burro;
- **in basso, vicino al vertice**: gli alimenti ricchi d'acqua, con tutti i
  valori bassi: verdura, frutta fresca, pesce, carni fresche, bevande
  alcoliche. Il vertice è sotto l'origine perché l'origine è la media degli
  alimenti, non lo zero;
- **lungo il braccio sinistro**, tra il vertice e i grassi: carni conservate,
  formaggi e uova, che aggiungono lipidi a un contenuto proteico che il piano
  rappresenta poco (le proteine sono su PC3).

I dolci occupano lo spazio tra i due bracci perché contengono sia carboidrati
sia grassi. Gli alimenti più estremi su PC3, quindi poco visibili nel piano,
sono quelli molto proteici, come l'isolato proteico di soia, lo stoccafisso e
l'uovo in polvere.

## Lettura del biplot 3D

La terza dimensione separa gli alimenti per contenuto proteico, a parità di
carboidrati e lipidi:

- **verso l'alto** (proteine): isolato proteico di soia (PC3 ≈ 75), stoccafisso
  secco (≈ 68), uovo in polvere (≈ 38), ciccioli e bottarga (≈ 30). Nel piano
  PC1–PC2 sono vicini al vertice o al braccio dei grassi, qui si staccano;
- per categoria, i punteggi medi su PC3 più alti sono di carni conservate
  (≈ 10), legumi (≈ 9), carni fresche (≈ 8), formaggi (≈ 8) e pesce (≈ 7);
- **verso il basso**: oli e grassi (≈ −15), bevande alcoliche (≈ −12), frutta
  e verdura (≈ −9), cioè alimenti con poche proteine.

Il braccio sinistro della V del biplot 2D (carni conservate, formaggi, uova) si
solleva quindi lungo PC3: questi alimenti sono ricchi sia di grassi sia di
proteine. Il fattore delle frecce in 3D è 72,4 (71,9 nel piano).

## Imputazioni

| Categoria | Mediana della fibra (g) | Valori osservati | Valori imputati |
|---|---:|---:|---:|
| Dolci | 0,00005 | 32 | 10 |
| Frutta secca a guscio e semi oleaginosi | 9,4 | 17 | 1 |
| Prodotti vari | 0,0 | 9 | 12 |
| Verdure e ortaggi | 2,1 | 96 | 1 |

La mediana dei dolci è 0,00005 g perché, con un numero pari di valori, cade tra
uno zero e una traccia (0,0001): in pratica zero. Per i "Prodotti vari" la
mediana è zero, ma si basa su 9 valori soltanto, e prodotti come cacao amaro,
tè in foglie e caffè tostato hanno nella realtà molta fibra: per loro
l'imputazione sottostima (vedi [Limiti](04_limiti_e_sviluppi.md)). L'effetto
sul biplot è minimo, perché la fibra contribuisce poco a PC1 e PC2.

---

[Indice della PCA](README.md)
