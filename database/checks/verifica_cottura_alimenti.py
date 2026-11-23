"""Verifica in sola lettura la tabella cottura_alimento rispetto all'anagrafica.

Controlli:
- ogni alimento di ``anagrafica_alimenti`` ha esattamente una riga di cottura;
- un alimento cotto ha il crudo, un alimento non cotto no (anche se i vincoli
  CHECK del database lo garantiscono già, il controllo non vi si affida);
- il crudo di riferimento è diverso dall'alimento e non è a sua volta cotto.

Esce con codice 1 se un controllo fallisce.
"""

import argparse
import sys

import sqlalchemy as sa

from app.core.database import engine


QUERY_ANAGRAFICA = sa.text("SELECT codice_alimento FROM anagrafica_alimenti")
QUERY_COTTURA = sa.text(
    "SELECT codice_alimento, stato_cottura, codice_alimento_crudo FROM cottura_alimento"
)


def verifica_cottura(motore=None):
    """Restituisce un riepilogo con conteggi ed elenco dei problemi trovati."""
    motore = engine if motore is None else motore
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        anagrafica = set(connessione.execute(QUERY_ANAGRAFICA).scalars())
        righe = connessione.execute(QUERY_COTTURA).all()
        connessione.rollback()

    stati = {codice: bool(stato) for codice, stato, _ in righe}
    problemi = []
    problemi += [f"{codice}: senza riga di cottura" for codice in sorted(anagrafica - stati.keys())]
    problemi += [f"{codice}: riga di cottura senza alimento" for codice in sorted(stati.keys() - anagrafica)]
    for codice, stato, crudo in sorted(righe):
        if stato and crudo is None:
            problemi.append(f"{codice}: cotto senza crudo")
        elif not stato and crudo is not None:
            problemi.append(f"{codice}: non cotto ma con crudo {crudo}")
        elif crudo is not None:
            if crudo == codice:
                problemi.append(f"{codice}: collegato a sé stesso")
            elif stati.get(crudo):
                problemi.append(f"{codice}: crudo {crudo} è a sua volta cotto")
            elif crudo not in stati:
                problemi.append(f"{codice}: crudo {crudo} senza riga di cottura")

    cotti = sum(stati.values())
    return {
        "esito": "fallito" if problemi else "superato",
        "alimenti_in_anagrafica": len(anagrafica),
        "righe_cottura": len(righe),
        "alimenti_cotti": cotti,
        "alimenti_non_cotti": len(righe) - cotti,
        "crudi_di_riferimento": len({crudo for _, _, crudo in righe if crudo is not None}),
        "problemi": problemi,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)
    riepilogo = verifica_cottura()
    for chiave, valore in riepilogo.items():
        if chiave != "problemi":
            print(f"{chiave}: {valore}")
    for problema in riepilogo["problemi"]:
        print(f"  - {problema}")
    return 0 if riepilogo["esito"] == "superato" else 1


if __name__ == "__main__":
    sys.exit(main())
