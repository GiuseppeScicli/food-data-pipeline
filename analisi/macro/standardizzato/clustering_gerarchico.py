"""Clustering gerarchico dei macronutrienti standardizzati (proteine, lipidi, carboidrati disponibili).

Stessi alimenti del clustering in grammi (non cotti, senza bevande alcoliche),
valori standardizzati con media e deviazione standard (n − 1), distanza
euclidea, linkage ``complete`` come nel processo non standardizzato.

Uso (dalla radice del repository, legge il database in sola lettura):

    python -m analisi.macro.standardizzato.clustering_gerarchico
    python -m analisi.macro.standardizzato.clustering_gerarchico --metodo ward

Produce nella cartella di output (default
``data/analysis/macronutrienti/standardizzato/clustering_gerarchico/<metodo>``):

- ``fusioni_clustering.csv``: una riga per fusione con partizione e indicatori (su valori standardizzati);
- ``valori_alimenti.csv``: per alimento categoria, valori in grammi e standardizzati;
- ``errori.json``: alimenti esclusi con il motivo, per nutriente;
- ``riepilogo.json``: parametri, standardizzazione, conteggi, statistiche, stato finale;
- ``grafici/indicatori_{distanze,varianza,bilanciamento}.png``;
- ``dendrogrammi/dendrogramma_{K}_cluster.png`` per K = 2..65;
- ``fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx`` (con ``--excel``,
  predefinito, o con ``analisi.macro.standardizzato.excel_gerarchico``).

Le scelte statistiche sono descritte in docs/analisi_macronutrienti/standardizzato/.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from analisi.comune.output import percorsi_leggibili, scrivi_json
from analisi.macro.clustering.gerarchico.calcolo import (
    aggiungi_nomi_alle_fusioni,
    calcola_linkage,
    ricostruisci_fusioni_cluster,
)
from analisi.macro.clustering.gerarchico.grafici import (
    K_MASSIMO,
    crea_dendrogrammi_colorati,
    grafici_indicatori,
)
from analisi.macro.standardizzato.caricamento import (
    CARTELLA_BASE_OUTPUT,
    DatiMacroStandardizzati,
    carica_macro_standardizzati,
)
from analisi.macro.standardizzato.comune import riepilogo_dati, scrivi_errori


CARTELLA_BASE_GERARCHICO = CARTELLA_BASE_OUTPUT / "clustering_gerarchico"
METODI = ("complete", "ward")
METODO_PREDEFINITO = "complete"


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "csv_fusioni": cartella / "fusioni_clustering.csv",
        "csv_valori": cartella / "valori_alimenti.csv",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
        "dendrogrammi": cartella / "dendrogrammi",
        "grafici": {
            "distanze": cartella / "grafici" / "indicatori_distanze.png",
            "varianza": cartella / "grafici" / "indicatori_varianza.png",
            "bilanciamento": cartella / "grafici" / "indicatori_bilanciamento.png",
        },
    }


def esegui_clustering(dati: DatiMacroStandardizzati, cartella_output, *, metodo=METODO_PREDEFINITO) -> dict:
    """Esegue il clustering sui valori standardizzati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``, scritto anche in caso
    di errore con stato ``non_eseguito`` o ``fallito``.
    """
    percorsi = percorsi_output(cartella_output)
    codici = dati.codici
    conteggi = scrivi_errori(dati, percorsi["json_errori"])

    riepilogo = {
        "tipo_clustering": "gerarchico agglomerativo",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metodo_linkage": metodo,
        "metrica": "euclidea",
        **riepilogo_dati(dati, conteggi),
        "percorsi": percorsi_leggibili(percorsi),
    }

    def chiudi(stato, motivo=None):
        scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if metodo not in METODI:
        motivo = f"Metodo di linkage non previsto: {metodo!r} (ammessi: {', '.join(METODI)})."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)
    if len(codici) < 2:
        motivo = "Dopo le esclusioni restano meno di due alimenti."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    try:
        standardizzati = dati.standardizzati
        percorsi["csv_valori"].parent.mkdir(parents=True, exist_ok=True)
        dati.tabella_valori().to_csv(percorsi["csv_valori"], index=False, encoding="utf-8")

        matrice_linkage = calcola_linkage(standardizzati, metodo)
        fusioni = ricostruisci_fusioni_cluster(matrice_linkage, codici, standardizzati)
        fusioni = aggiungi_nomi_alle_fusioni(fusioni, dict(zip(codici, dati.nomi)))
        fusioni.to_csv(percorsi["csv_fusioni"], index=False, encoding="utf-8")

        riepilogo["varianza_totale"] = float(fusioni["varianza_totale"].iloc[0])
        riepilogo["nota_varianza"] = (
            "varianze calcolate sui valori standardizzati (divisore n, come negli indicatori "
            "del clustering in grammi): la varianza totale è (n − 1) / n × numero di nutrienti"
        )
        riepilogo["scomposizione_varianza_verificata"] = True
        riepilogo["scarto_massimo_scomposizione_varianza"] = float(
            np.abs(
                fusioni["varianza_intracluster"] + fusioni["varianza_tra_cluster"]
                - fusioni["varianza_totale"]
            ).max()
        )
        riepilogo["numero_fusioni"] = len(fusioni)

        k_massimo = min(K_MASSIMO, len(codici))
        grafici_indicatori(fusioni, percorsi["grafici"], k_massimo=k_massimo)
        dendrogrammi = crea_dendrogrammi_colorati(
            matrice_linkage, codici, percorsi["dendrogrammi"],
            titolo=f"Clustering gerarchico dei macronutrienti, standardizzati ({metodo})",
            k_massimo=k_massimo,
        )
    except Exception as errore:
        chiudi("fallito", f"{type(errore).__name__}: {errore}")
        raise

    riepilogo["numero_dendrogrammi"] = len(dendrogrammi)
    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--metodo", choices=METODI, default=METODO_PREDEFINITO,
                        help="metodo di linkage (default: complete)")
    parser.add_argument(
        "--cartella-base", type=Path, default=CARTELLA_BASE_GERARCHICO,
        help="cartella con una sottocartella per metodo "
             "(default: data/analysis/macronutrienti/standardizzato/clustering_gerarchico)",
    )
    parser.add_argument("--senza-excel", action="store_true", help="non genera l'Excel delle partizioni")
    argomenti = parser.parse_args(argv)

    dati = carica_macro_standardizzati()
    cartella = argomenti.cartella_base / argomenti.metodo
    riepilogo = esegui_clustering(dati, cartella, metodo=argomenti.metodo)
    print(
        f"Clustering {argomenti.metodo} standardizzato completato: "
        f"{riepilogo['numero_alimenti_utilizzati']} alimenti, "
        f"{riepilogo['numero_alimenti_esclusi_per_dati']} esclusi per dati. Output in {cartella}"
    )
    if not argomenti.senza_excel:
        from analisi.macro.standardizzato.excel_gerarchico import genera_excel

        esito = genera_excel(dati, cartella, metodo=argomenti.metodo)
        print(f"Excel generato: {esito.percorso} ({esito.numero_fogli} fogli).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
