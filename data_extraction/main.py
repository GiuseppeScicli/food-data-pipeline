"""Entry point della pipeline di estrazione CREA."""

import argparse

if __package__:
    from .Crea_data.extraction_procedure.pipeline import (
        MODALITA_LINK_AMMESSE,
        esegui_pipeline,
    )
else:
    # Supporta anche `python data_extraction/main.py`: in questa
    # modalita Python non conosce il package e aggiunge al path soltanto la
    # directory che contiene questo file.
    import sys
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(project_root))
    from data_extraction.Crea_data.extraction_procedure.pipeline import (
        MODALITA_LINK_AMMESSE,
        esegui_pipeline,
    )


def _leggi_argomenti(argv=None):
    parser = argparse.ArgumentParser(
        description="Esegue l'estrazione dei dati CREA."
    )
    parser.add_argument(
        "--modalita-link",
        choices=sorted(MODALITA_LINK_AMMESSE),
        default="aggiorna",
        help=(
            "'aggiorna' sincronizza e scarica; 'esistenti' usa soltanto "
            "food_links.json e gli HTML locali."
        ),
    )
    parser.add_argument(
        "--consenti-risultati-parziali",
        action="store_true",
        help="Prosegue anche quando non tutti gli HTML sono disponibili.",
    )
    parser.add_argument(
        "--limite",
        type=int,
        default=None,
        help="Elabora soltanto i primi N alimenti senza creare snapshot.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    """Interpreta gli argomenti ed esegue l'estrazione richiesta."""
    argomenti = _leggi_argomenti(argv)

    return esegui_pipeline(
        consenti_risultati_parziali=(
            argomenti.consenti_risultati_parziali
        ),
        modalita_link=argomenti.modalita_link,
        limite=argomenti.limite,
    )


if __name__ == "__main__":
    main()
