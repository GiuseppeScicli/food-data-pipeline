# Interpretazione dei risultati

Interpretazione complessiva del progetto `food-data-pipeline`, dalla fonte CREA
alle analisi nutrizionali e semantiche. È scritta per servire da **base per una
presentazione** (PowerPoint o simili): ogni file unisce un **discorso
interpretativo** e una sezione **"Materiale per la presentazione"** che indica
quali grafici, tabelle ed Excel usare, con il percorso esatto e che cosa
evidenziare.

## Come usare questa cartella

- **Ogni file è autonomo** e corrisponde a 1–3 slide. Le sezioni "Messaggio per
  la slide" contengono la frase chiave già pronta.
- Il materiale in `data/analysis/` **è escluso da Git**: i percorsi indicati
  funzionano in locale dopo aver eseguito le analisi. I PNG si inseriscono
  direttamente. Gli HTML interattivi (grafici 3D) vanno mostrati dal vivo
  oppure catturati come screenshot o registrazione dello schermo.
- Gli schemi Mermaid, cioè il flusso della pipeline, il diagramma del database
  e l'imbuto degli alimenti, si vedono su GitHub e si esportano come immagine
  (per esempio da mermaid.live).
- I numeri vengono dai file `riepilogo.json` e dalla documentazione delle
  analisi in `docs/analisi_*`. Nessuna analisi è stata rieseguita per scrivere
  questi documenti. Le uniche elaborazioni aggiuntive sono letture descrittive
  delle partizioni salvate (categorie e medie dei cluster dei macronutrienti),
  dichiarate dove compaiono.

## Struttura

### 0. Contesto

| File | Contenuto |
|---|---|
| [01_crea_e_fonte_dati.md](00_contesto/01_crea_e_fonte_dati.md) | Che cos'è il CREA, che cosa contiene la fonte, punti di forza e limiti |
| [02_estrazione_dati.md](00_contesto/02_estrazione_dati.md) | Pipeline di estrazione: fasi, validazione, batch atomico, snapshot |
| [03_database.md](00_contesto/03_database.md) | Database PostgreSQL: struttura, regole sui dati, popolamento e verifica, arricchimenti |
| [04_dalla_base_dati_alle_analisi.md](00_contesto/04_dalla_base_dati_alle_analisi.md) | Perimetro di ogni analisi, regole comuni, campioni non casuali |
| [05_metodologia_comune.md](00_contesto/05_metodologia_comune.md) | PCA, clustering con due metodi, stabilità con ARI e AMI |

### 1–4. Analisi nutrizionali

| Area | PCA | Clustering | Stabilità | Altro |
|---|---|---|---|---|
| [Macronutrienti](01_macronutrienti/README.md) | [Grammi](01_macronutrienti/01_pca_grammi.md) · [Standardizzata](01_macronutrienti/04_pca_standardizzata.md) | [Grammi](01_macronutrienti/02_clustering_grammi.md) · [Standardizzato](01_macronutrienti/05_clustering_standardizzato.md) | [Grammi](01_macronutrienti/03_stabilita_grammi.md) · [Standardizzata](01_macronutrienti/06_stabilita_standardizzata.md) | [**Confronto dell'omogeneità**](01_macronutrienti/07_confronto_omogeneita.md) |
| [Aminoacidi](02_aminoacidi/README.md) | [PCA](02_aminoacidi/01_pca.md) | [Clustering](02_aminoacidi/02_clustering.md) | [Stabilità](02_aminoacidi/03_stabilita.md) | |
| [Vitamine](03_vitamine/README.md) | [PCA](03_vitamine/01_pca.md) | [Clustering](03_vitamine/02_clustering.md) | [Stabilità](03_vitamine/03_stabilita.md) | |
| [Minerali](04_minerali/README.md) | [PCA](04_minerali/01_pca.md) | [Clustering](04_minerali/02_clustering.md) | [Stabilità](04_minerali/03_stabilita.md) | |

### 5. Sintesi delle analisi nutrizionali

[Indice](05_sintesi_nutrienti/README.md) ·
[Confronto tra le aree](05_sintesi_nutrienti/01_confronto_tra_aree.md) ·
[Lezioni metodologiche e limiti](05_sintesi_nutrienti/02_lezioni_e_limiti.md)

### 6. Semantica

[Indice](06_semantica/README.md) ·
[Dati ed embedding](06_semantica/01_dati_ed_embedding.md) ·
[PCA](06_semantica/02_pca.md) ·
[Clustering](06_semantica/03_clustering.md) ·
[Stabilità e qualità](06_semantica/04_stabilita_e_qualita.md) ·
[**Risposta alla domanda**](06_semantica/05_conclusione.md)

## Il racconto in sette messaggi

1. **Fonte unica e autorevole**: 900 alimenti CREA, 28 807 misurazioni,
   estratte con una pipeline validata e caricate in un database verificato
   (23/23 confronti superati).
2. **Perimetro pulito**: alimenti non cotti, nessun dato inventato; ogni area
   usa gli alimenti con tutte le sue variabili (766, 142, 433, 484).
3. **Tre macronutrienti bastano**: spiegano il 98 % delle differenze
   nutrizionali.
4. **Cinque famiglie nutrizionali stabili** (acquosi, proteici magri, proteici
   e grassi, amidacei, grassi). La standardizzazione le separa prima e in modo
   più omogeneo.
5. **I micronutrienti confermano la nutrizione nota**: qualità proteica animale
   contro vegetale e lisina dei cereali; calcio, ferro e sodio come "firme";
   super-fonti di vitamine.
6. **Due metodi, una verifica**: ARI e AMI distinguono i gruppi robusti da
   quelli che dipendono dall'algoritmo. Ricorre il pattern "stessi gruppi,
   ordine diverso".
7. **Il sapore si può rappresentare, ma è un continuum**: gli embedding trovano
   famiglie di sapore e associazioni trasversali, con gruppi sovrapposti.

## Scaletta completa suggerita (circa 30–35 slide)

| # | Sezione | Slide | File di riferimento |
|---:|---|---|---|
| 1 | Apertura | Titolo, obiettivo del progetto, i 7 messaggi | questo file |
| 2–3 | Fonte | Il CREA; la fonte in numeri | [01](00_contesto/01_crea_e_fonte_dati.md) |
| 4–5 | Estrazione | Dal web ai dati; affidabilità by design | [02](00_contesto/02_estrazione_dati.md) |
| 6–8 | Database | Struttura; copertura dei nutrienti; qualità e verifica | [03](00_contesto/03_database.md) |
| 9 | Perimetro | Quali alimenti entrano in ogni analisi | [04](00_contesto/04_dalla_base_dati_alle_analisi.md) |
| 10–11 | Metodo | Tre passi; come leggere ARI e AMI | [05](00_contesto/05_metodologia_comune.md) |
| 12–21 | Macronutrienti | Scaletta in [README dei macronutrienti](01_macronutrienti/README.md) | cartella 01 |
| 22–24 | Aminoacidi | Perimetro e PCA; clustering; stabilità | cartella 02 |
| 25–26 | Vitamine | PCA e super-fonti; stabilità | cartella 03 |
| 27–28 | Minerali | PCA e gruppi firma; la trappola della quota | cartella 04 |
| 29–30 | Sintesi | Quadro d'insieme; lezioni e limiti | cartella 05 |
| 31–35 | Semantica | Idea, struttura, gruppi, stabilità, risposta | cartella 06 |
| 36 | Chiusura | Sviluppi futuri e contatti | [Lezioni e limiti](05_sintesi_nutrienti/02_lezioni_e_limiti.md), [Conclusione semantica](06_semantica/05_conclusione.md) |

## Da verificare prima di presentare

- Informazioni storiche sul CREA (vedi la nota in
  [01_crea_e_fonte_dati.md](00_contesto/01_crea_e_fonte_dati.md)).
- Che i file in `data/analysis/` siano quelli delle esecuzioni citate (date
  del 23–25 novembre 2026 nella documentazione delle analisi). Se un'analisi
  viene rieseguita, i numeri qui riportati vanno ricontrollati.

---

[Indice della documentazione](../README.md)
