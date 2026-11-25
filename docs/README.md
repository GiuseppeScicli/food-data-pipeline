# food-data-pipeline

Pipeline in Python che estrae, valida e salva in un database i dati nutrizionali
degli alimenti, con un'applicazione leggera per gestirli.

## Ambiente

Il progetto usa l'ambiente conda `food_data_pipeline_project`:

```bash
conda activate food_data_pipeline_project
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

`requirements.txt` contiene le dipendenze del progetto; `requirements-dev.txt` aggiunge
gli strumenti di test (pytest, pytest-cov).

## Documentazione

- [Estrazione dei dati CREA](data_extraction/README.md)
- [Database alimentare](database/README.md)
- [Stato di cottura degli alimenti](../data_cottura/README.md)
- [Chiavi degli alimenti](../chiavi/README.md)
- [Analisi dei macronutrienti](analisi_macronutrienti/README.md): [clustering gerarchico](analisi_macronutrienti/clustering_gerarchico/README.md), [PCA](analisi_macronutrienti/pca/README.md), [k-means](analisi_macronutrienti/kmeans/README.md), [confronto k-means vs gerarchico](analisi_macronutrienti/confronto_kmeans_gerarchico/README.md), [analisi standardizzate](analisi_macronutrienti/standardizzato/README.md)
- [Analisi dei minerali](analisi_minerali/README.md): [PCA](analisi_minerali/pca/README.md), [clustering gerarchico](analisi_minerali/clustering_gerarchico/README.md), [confronto complete vs ward](analisi_minerali/confronto_complete_ward/README.md)
- [Analisi degli aminoacidi essenziali](analisi_aminoacidi/README.md): [PCA](analisi_aminoacidi/pca/README.md), [clustering gerarchico](analisi_aminoacidi/clustering_gerarchico/README.md), [confronto complete vs ward](analisi_aminoacidi/confronto_complete_ward/README.md)
- [Analisi delle vitamine](analisi_vitamine/README.md): [PCA](analisi_vitamine/pca/README.md), [clustering gerarchico](analisi_vitamine/clustering_gerarchico/README.md), [confronto complete vs ward](analisi_vitamine/confronto_complete_ward/README.md)
- [Analisi semantica](analisi_semantica/README.md): [embedding delle chiavi](analisi_semantica/embedding/README.md), [clustering gerarchico](analisi_semantica/clustering_gerarchico/README.md), [PCA](analisi_semantica/pca/README.md), [k-means](analisi_semantica/clustering_kmeans/README.md), [confronto k-means vs gerarchico](analisi_semantica/confronto_kmeans_gerarchico/README.md)
- [Interpretazione dei risultati](interpretazione_risultati/README.md): lettura complessiva dalla fonte CREA alla semantica, con i riferimenti per la presentazione
- [Playbackground: prototipi del motore logico](playbackground/README.md)
- [Telemetria dei test](../test-metrics/README.md)
