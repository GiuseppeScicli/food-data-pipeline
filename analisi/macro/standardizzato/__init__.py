"""Analisi dei macronutrienti su valori standardizzati (z): PCA, k-means, gerarchico e confronto.

Stesso processo delle analisi in ``analisi.macro`` (che restano sui grammi non
standardizzati), sugli stessi 766 alimenti del clustering: non cotti, senza
bevande alcoliche, con proteine, lipidi e carboidrati disponibili. Ogni
variabile è standardizzata con media e deviazione standard (n − 1), così pesa
1/3 nelle distanze e nella PCA invece della sua quota di varianza in grammi.

Ordine di esecuzione (dalla radice del repository, database in sola lettura):

    python -m analisi.macro.standardizzato.esegui_tutto

oppure i singoli moduli ``pca``, ``clustering_gerarchico``, ``clustering_kmeans``
e ``confronto``. Le scelte sono descritte in docs/analisi_macronutrienti/standardizzato/.
"""
