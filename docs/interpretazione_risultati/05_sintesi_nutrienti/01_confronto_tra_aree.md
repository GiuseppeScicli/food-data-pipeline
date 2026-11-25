# Confronto tra le aree nutrizionali

## Il quadro d'insieme

| | Macronutrienti (grammi) | Macronutrienti (z) | Aminoacidi | Vitamine | Minerali |
|---|---|---|---|---|---|
| Alimenti | 766 (PCA: 779) | 766 | 142 | 433 | 484 |
| Variabili | 3 (PCA: 5) | 3 | 9 | 5 | 5 |
| Scala | grammi | z-score | z-score | z-score | z-score |
| Varianza con 2 componenti | 89,2 % | 74,0 % | 53,9 % | 65,7 % | 63,5 % |
| Componenti oltre Kaiser | — (non standardizzata) | 1 | 3 | 2 | 2 (+ PC3 a 0,96) |
| Significato di PC1 | carboidrati | vegetale contro animale e grasso | ricchezza in essenziali | fegati (B + A) | contenuto minerale complessivo |
| Metodi confrontati | k-means / complete | k-means / complete | complete / Ward | complete / Ward | complete / Ward |
| ARI a K = 2 | 0,80 | 0,00 | 0,00 | 1,00 (5 estremi) | 0,01 |
| Miglior accordo a K ≤ 16 | ARI 0,80 (K = 2) | ARI 0,72 (K = 16) | ARI 0,77–0,78 (K = 9–12) | ARI 0,49 (K = 12) | ARI 0,41 (K = 11) |
| ARI tipico a K alti | ~0,57 | ~0,50 | 0,43–0,85 | 0,40–0,54 | 0,20–0,65 |
| AMI tipico a K alti | ~0,77 | ~0,75 | 0,71–0,88 | 0,74–0,81 | 0,51–0,81 |
| Gruppi stabili | ricchi di carboidrati, grassi, proteici e grassi, proteici magri, acquosi | le stesse cinque famiglie + legumi | animali, uova e latticini, legumi, cereali e frutta secca, vegetali poco proteici | super-fonti: fegati, germe e crusca, vegetali ricchi di vitamina C, fonti di vitamine B | estremi, salumi, frutta secca e legumi, formaggi stagionati |

*Attenzione al confronto diretto: nei macronutrienti si confrontano k-means e
complete, nelle altre aree complete e Ward. Le coppie di metodi sono diverse,
quindi i valori di ARI vanno confrontati come ordine di grandezza, non come
classifica esatta.*

## Cinque osservazioni trasversali

### 1. Più la struttura è "concentrata", più i gruppi sono stabili

I macronutrienti in grammi hanno quasi tutta la varianza in due direzioni
(89 %) e i gruppi grossolani sono stabili qualunque metodo si usi. Vitamine e
minerali hanno variabili poco correlate e varianza distribuita: i gruppi della
massa degli alimenti dipendono dal metodo. Gli aminoacidi stanno nel mezzo, ma
il campione piccolo e omogeneo per tipo (alimenti proteici) produce famiglie
nette a K intermedio.

### 2. Il gerarchico complete è un "rilevatore di anomalie" in tutte le aree

In ogni area il complete spende le prime divisioni su pochi alimenti estremi:
isolato di soia e stoccafisso, banane e macadamia, fegati, milza di bovino. E
conserva a lungo un grande gruppo residuo (554, 133, 388, 457 alimenti). È il
motivo ricorrente dell'**ARI basso a K basso** e del pattern **AMI alto, ARI
basso**: i metodi trovano gli stessi gruppi, ma li separano in ordine diverso.
Ward e k-means producono invece gruppi equilibrati e interpretabili per tipo di
alimento.

### 3. Quando i metodi concordano, i gruppi coincidono con la nutrizione nota

Le famiglie stabili non sono "scoperte" arbitrarie, ma corrispondono a
conoscenze nutrizionali consolidate:

- proteine animali contro vegetali, e lisina limitante nei cereali
  (aminoacidi);
- fonti di calcio (formaggi), di ferro e potassio (legumi, frutta secca), di
  sodio (salumi) (minerali);
- fegato come fonte di vitamina A e B2, vegetali freschi come fonte di
  vitamina C (vitamine);
- le cinque famiglie dei macronutrienti.

È una **validazione esterna implicita**: metodi non supervisionati, che non
conoscono le categorie, ritrovano distinzioni che la nutrizione conosce.

### 4. Le asimmetrie dominano i micronutrienti

In vitamine e minerali pochi alimenti eccezionali (fegati, olio di fegato di
merluzzo, germe di grano, guava, milza, salsa di soia) fissano la direzione
delle prime componenti e le prime divisioni. Lo z-score semplice, scelto per
uniformità tra le aree, non attenua le code. È la principale leva di
miglioramento: trasformazione logaritmica o metodi robusti.

### 5. Il trade-off tra numero di variabili e numero di alimenti

Ogni area ha dovuto scegliere tra più variabili, cioè un profilo più completo,
e più alimenti, cioè un campione più rappresentativo:

| Area | Scelta | Alternativa scartata |
|---|---|---|
| Aminoacidi | 9 essenziali → 142 alimenti | (nessuna: servono tutti per definire la qualità proteica) |
| Vitamine | 5 vitamine → 433 alimenti | + vitamina E → 136 alimenti |
| Minerali | 5 minerali → 484 alimenti | + magnesio, zinco, rame → ~207 alimenti |

È una scelta da rivendicare in presentazione: privilegia la solidità
statistica e l'assenza di dati inventati.

## Quale area dice di più sugli alimenti?

| Area | Forza del risultato | Perché |
|---|---|---|
| **Macronutrienti** | Alta | Campione completo, struttura concentrata, gruppi stabili e confermati da due scale diverse |
| **Aminoacidi** | Alta, su un perimetro ristretto | Famiglie stabili e nutrizionalmente sensate, ma solo 142 alimenti, quasi tutti proteici |
| **Minerali** | Media | Gruppi "firma" leggibili con Ward, ma stabili solo gli estremi e pochi gruppi |
| **Vitamine** | Media-bassa come classificazione, alta come elenco di super-fonti | Stabilità bassa oltre gli estremi; asimmetria fortissima |

## Messaggio per la slide

> "Quattro aree, un filo conduttore: dove la struttura dei dati è netta, metodi
> diversi trovano gli stessi gruppi, e quei gruppi coincidono con la nutrizione
> che conosciamo."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Quadro d'insieme | Tabella "Il quadro d'insieme" (ridotta alle righe alimenti, PC1, ARI migliore, gruppi stabili) | Questo file | Una colonna per area, colori coerenti con le sezioni |
| Stabilità a confronto | I quattro grafici ARI/AMI in una griglia 2 × 2 | `data/analysis/macronutrienti/clustering_confronto/grafici/ari_ami_per_k.png`, `data/analysis/aminoacidi/clustering_confronto/grafici/ari_ami_per_k.png`, `data/analysis/vitamine/clustering_confronto/grafici/ari_ami_per_k.png`, `data/analysis/minerali/clustering_confronto/grafici/ari_ami_per_k.png` | Stesso asse Y 0–1: si confrontano a colpo d'occhio |
| Varianza a confronto | Grafico a barre da costruire: varianza con 2 componenti per area | Riga "Varianza con 2 componenti" | Macro 89 % contro 54–66 % dei micronutrienti |
| Le cinque osservazioni | Cinque titoli con una riga ciascuno | Sezione "Cinque osservazioni" | Slide di sintesi prima della semantica |
| Trade-off variabili/alimenti | Tabella del trade-off | Osservazione 5 | — |

---

[Indice della sintesi](README.md) · Successivo: [Lezioni metodologiche e limiti](02_lezioni_e_limiti.md)
