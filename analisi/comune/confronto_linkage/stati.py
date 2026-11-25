"""Nomi dei due metodi, stati di un alimento in una coppia abbinata e loro colori.

Comuni ai confronti complete vs ward di minerali e aminoacidi.

I calcoli riusano ``analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo``,
le cui chiavi interne parlano di "kmeans" (righe) e "gerarchico" (colonne): qui
le righe sono il linkage ``complete`` e le colonne il linkage ``ward``. Le
traduzioni stanno solo in questo modulo, così Excel, grafico e riepilogo usano
i nomi corretti.
"""

METODO_RIGHE = "complete"
METODO_COLONNE = "ward"
NOME_RIGHE = "Complete"
NOME_COLONNE = "Ward"

IN_COMUNE = "in comune"
SOLO_RIGHE = "solo complete"
SOLO_COLONNE = "solo ward"

# Stessi colori del confronto dei macronutrienti (contrasto almeno 3:1 sul bianco).
COLORI_STATO = {
    IN_COMUNE: "#1a8a3a",
    SOLO_RIGHE: "#2078b7",
    SOLO_COLONNE: "#d78000",
}
CHIAVI_INDICI = {
    IN_COMUNE: "indici_comuni",
    SOLO_RIGHE: "indici_solo_kmeans",
    SOLO_COLONNE: "indici_solo_gerarchico",
}


def coppia_leggibile(coppia: dict) -> dict:
    """Coppia abbinata con le chiavi del riepilogo espresse con i nomi dei due metodi."""
    return {
        f"cluster_{METODO_RIGHE}": coppia["cluster_kmeans"],
        f"cluster_{METODO_COLONNE}": coppia["cluster_gerarchico"],
        f"alimenti_{METODO_RIGHE}": coppia["numerosita_kmeans"],
        f"alimenti_{METODO_COLONNE}": coppia["numerosita_gerarchico"],
        "in_comune": coppia["in_comune"],
        "jaccard": coppia["jaccard"],
        "debole": coppia["debole"],
    }
