import sys
from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sqlalchemy import bindparam, text

# rende importabile il package app/ eseguendo lo script da qualsiasi cartella
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.core.database import engine


MACRONUTRIENTI = ["Carboidrati disponibili (g)", "Lipidi (g)", "Proteine (g)"]
ALIMENTI_INTERESSE = ["Couscous, crudo", "Mais, dolce, in scatola, sgocciolato",
                      "Polenta, cruda", ""]
VALORE_TRACCE = 0.0001  # valore numerico assegnato ai dati "tr" (tracce)

query = text("""
    SELECT a.nome_alimento,
           m.nome_macronutriente,
           v.valore,
           v.valore_testuale
    FROM anagrafica_alimenti a
    JOIN corponutriente c ON c.codice_alimento = a.codice_alimento
    JOIN valore_macronutriente v ON v.id_corponutriente = c.id
    JOIN macronutriente m ON m.id = v.id_macronutriente
    WHERE m.nome_macronutriente IN :nomi
""").bindparams(bindparam("nomi", value=MACRONUTRIENTI, expanding=True))

with engine.connect() as connessione:
    valori = pd.read_sql(query, connessione)

# sostituisce le tracce con un valore piccolo ma diverso da zero
tracce = valori["valore"].isna() & (valori["valore_testuale"] == "tr")
valori.loc[tracce, "valore"] = VALORE_TRACCE

# una riga per alimento, una colonna per macronutriente
X = (
    valori.pivot(index="nome_alimento", columns="nome_macronutriente", values="valore")
    .reindex(columns=MACRONUTRIENTI)
    .reset_index()
)
X.columns.name = None

assert X.shape == (900, 4), f"Forma inattesa di X: {X.shape}"
assert not X[MACRONUTRIENTI].isna().any().any(), "Valori mancanti in X"
assert all(pd.api.types.is_numeric_dtype(X[col]) for col in MACRONUTRIENTI)

#print(X.head())


kmeans = KMeans(n_clusters=4, init = "random", random_state=42, n_init=10)

kmeans.fit(X[MACRONUTRIENTI])

print("Etichette dei cluster per ogni punto:", kmeans.labels_)
print("Coordinate dei centroidi:\n", kmeans.cluster_centers_)