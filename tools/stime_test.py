"""Stime delle durate dei test derivate da test-metrics/history.jsonl.

Le stime sono ricostruibili in qualsiasi momento: ``python -m tools.stime_test``.
"""

import argparse
import json
import math
import os
from pathlib import Path

VERSIONE_SCHEMA = 1
FINESTRA = 20
SOGLIA_PRELIMINARE = 5
STATI_COMPLETI = {"passed", "failed"}
ESITI_ESEGUITI = {"passed", "failed", "xfailed", "xpassed"}
MARKER_FUNZIONALI = ("unit", "integration", "smoke", "regression", "e2e", "performance")


def percentile(valori, quota):
    """Percentile con interpolazione lineare tra i ranghi (metodo inclusivo)."""
    ordinati = sorted(valori)
    posizione = (len(ordinati) - 1) * quota
    basso, alto = math.floor(posizione), math.ceil(posizione)
    return ordinati[basso] + (ordinati[alto] - ordinati[basso]) * (posizione - basso)


def riassunto(valori):
    p50 = round(percentile(valori, 0.5), 3)
    p90 = round(percentile(valori, 0.9), 3)
    affidabilita = "preliminary" if len(valori) < SOGLIA_PRELIMINARE else "measured"
    descrizione = f"tipico ~{p50:g} s; prudente ~{p90:g} s; n={len(valori)}"
    if affidabilita == "preliminary":
        descrizione += " (stima preliminare)"
    return {"n": len(valori), "p50": p50, "p90": p90, "reliability": affidabilita, "summary": descrizione}


def chiave_ambiente(record):
    # Versione Python completa: ambienti conda diversi differiscono spesso solo nella patch.
    ambiente = record.get("environment", {})
    return (
        f"{ambiente.get('context', '?')}|{ambiente.get('platform', '?')}"
        f"|py{ambiente.get('python', '?')}|db={ambiente.get('db_profile', '?')}"
    )


def chiave_selezione(record):
    selezione = record.get("invocation", {}).get("selection", {})
    parti = list(selezione.get("args") or ["<testpaths>"])
    if selezione.get("markexpr"):
        parti.append(f"-m {selezione['markexpr']!r}")
    if selezione.get("keyword"):
        parti.append(f"-k {selezione['keyword']!r}")
    if selezione.get("last_failed"):
        parti.append("--lf")
    if selezione.get("failed_first"):
        parti.append("--ff")
    if selezione.get("maxfail"):
        parti.append(f"--maxfail={selezione['maxfail']}")
    if selezione.get("coverage"):
        parti.append("--cov")
    return " ".join(parti)


def durata_test(test):
    return test.get("setup", 0.0) + test.get("call", 0.0) + test.get("teardown", 0.0)


def leggi_storico(percorso):
    record, righe_non_valide = [], 0
    if not percorso.exists():
        return record, righe_non_valide
    with open(percorso, encoding="utf-8") as file:
        for riga in file:
            if not riga.strip():
                continue
            try:
                valore = json.loads(riga)
            except json.JSONDecodeError:
                righe_non_valide += 1
                continue
            if isinstance(valore, dict) and valore.get("schema_version") == VERSIONE_SCHEMA:
                record.append(valore)
            else:
                righe_non_valide += 1
    return record, righe_non_valide


def genera_stime(record, righe_non_valide=0):
    """Calcola le stime in modo deterministico; l'ordine dei record è quello dello storico."""
    completi = [r for r in record if r.get("session_status") in STATI_COMPLETI]

    suite = {}
    sovraccarico = {}
    for r in completi:
        ambiente = chiave_ambiente(r)
        voce = suite.setdefault((ambiente, chiave_selezione(r)), [])
        voce.append(r)
        eseguiti = [t for t in r.get("tests", []) if t.get("outcome") in ESITI_ESEGUITI]
        residuo = r["wall_clock_seconds"] - sum(durata_test(t) for t in r.get("tests", []))
        if eseguiti:
            sovraccarico.setdefault(ambiente, []).append(max(residuo, 0.0))

    misure_test = {}
    for r in record:
        ambiente = chiave_ambiente(r)
        for t in r.get("tests", []):
            if t.get("outcome") not in ESITI_ESEGUITI:
                continue
            voce = misure_test.setdefault((ambiente, t["nodeid"]), {"durate": []})
            voce["durate"].append(durata_test(t))
            voce["markers"] = t.get("markers", [])
            voce["last_measured"] = r.get("finished_at")

    risultato_suite = []
    for (ambiente, selezione), esecuzioni in sorted(suite.items()):
        recenti = esecuzioni[-FINESTRA:]
        ultima = recenti[-1]
        risultato_suite.append({
            "environment": ambiente,
            "selection": selezione,
            "categories": sorted({c for r in recenti for c in r.get("categories", [])}),
            "wall_clock_seconds": riassunto([r["wall_clock_seconds"] for r in recenti]),
            "last_measured": ultima.get("finished_at"),
            "last_commit": ultima.get("git", {}).get("commit"),
            "last_test_count": len(ultima.get("tests", [])),
        })

    risultato_test = []
    for (ambiente, nodeid), voce in sorted(misure_test.items()):
        risultato_test.append({
            "environment": ambiente,
            "nodeid": nodeid,
            "markers": voce["markers"],
            "duration_seconds": riassunto(voce["durate"][-FINESTRA:]),
            "last_measured": voce["last_measured"],
        })

    risultato_sovraccarico = [
        {"environment": ambiente, "overhead_seconds": riassunto(valori[-FINESTRA:])}
        for ambiente, valori in sorted(sovraccarico.items())
    ]

    # Stime derivate per categoria: somma delle mediane dei test più il sovraccarico osservato.
    risultato_categorie = []
    for ambiente in sorted({t["environment"] for t in risultato_test}):
        extra = next(
            (s["overhead_seconds"] for s in risultato_sovraccarico if s["environment"] == ambiente),
            {"p50": 0.0, "p90": 0.0},
        )
        for categoria in MARKER_FUNZIONALI:
            membri = [
                t for t in risultato_test
                if t["environment"] == ambiente and categoria in t["markers"]
            ]
            if not membri:
                continue
            p50 = round(sum(t["duration_seconds"]["p50"] for t in membri) + extra["p50"], 3)
            p90 = round(sum(t["duration_seconds"]["p90"] for t in membri) + extra["p90"], 3)
            risultato_categorie.append({
                "environment": ambiente,
                "category": categoria,
                "tests": len(membri),
                "estimated_seconds": {
                    "p50": p50,
                    "p90": p90,
                    "reliability": "derived",
                    "summary": f"tipico ~{p50:g} s; prudente ~{p90:g} s (stima derivata)",
                },
                "min_test_samples": min(t["duration_seconds"]["n"] for t in membri),
                "last_measured": max(t["last_measured"] or "" for t in membri) or None,
            })

    return {
        "schema_version": VERSIONE_SCHEMA,
        "source": "history.jsonl",
        "window": FINESTRA,
        "records_read": len(record),
        "records_used_for_suites": len(completi),
        "invalid_lines": righe_non_valide,
        "suites": risultato_suite,
        "categories": risultato_categorie,
        "overhead": risultato_sovraccarico,
        "tests": risultato_test,
    }


def aggiorna_stime(directory):
    """Rigenera estimates.json da history.jsonl con sostituzione atomica."""
    directory = Path(directory)
    stime = genera_stime(*leggi_storico(directory / "history.jsonl"))
    destinazione = directory / "estimates.json"
    temporaneo = directory / f"estimates.{os.getpid()}.tmp"
    try:
        with open(temporaneo, "w", encoding="utf-8", newline="\n") as file:
            json.dump(stime, file, ensure_ascii=False, indent=2, sort_keys=True)
            file.write("\n")
        os.replace(temporaneo, destinazione)
    finally:
        temporaneo.unlink(missing_ok=True)
    return stime


def main(argv=None):
    parser = argparse.ArgumentParser(description="Rigenera e mostra le stime delle durate dei test.")
    parser.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent.parent / "test-metrics")
    argomenti = parser.parse_args(argv)
    stime = aggiorna_stime(argomenti.dir)
    print(f"Record letti: {stime['records_read']} (righe non valide: {stime['invalid_lines']})")
    if not stime["suites"]:
        print("Nessuna esecuzione completa registrata: durata sconosciuta.")
    for suite in stime["suites"]:
        print(f"[{suite['environment']}] {suite['selection']}: {suite['wall_clock_seconds']['summary']}")
    for categoria in stime["categories"]:
        print(f"[{categoria['environment']}] categoria {categoria['category']}: "
              f"{categoria['estimated_seconds']['summary']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
