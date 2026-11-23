"""Stati di un alimento in una coppia abbinata e loro colori, condivisi da Excel e grafico 3D."""

IN_COMUNE = "in comune"
SOLO_KMEANS = "solo k-means"
SOLO_GERARCHICO = "solo gerarchico"

# Ordine di presentazione e colori (contrasto almeno 3:1 sul bianco, ben distinti tra loro).
COLORI_STATO = {
    IN_COMUNE: "#1a8a3a",
    SOLO_KMEANS: "#2078b7",
    SOLO_GERARCHICO: "#d78000",
}
CHIAVI_INDICI = {
    IN_COMUNE: "indici_comuni",
    SOLO_KMEANS: "indici_solo_kmeans",
    SOLO_GERARCHICO: "indici_solo_gerarchico",
}
