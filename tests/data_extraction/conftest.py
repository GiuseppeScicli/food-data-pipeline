"""Fixture condivise per i test della pipeline."""

import pytest


@pytest.fixture
def dati_anagrafica_alimenti(tmp_path):
    """Crea HTML di prova e restituisce codici e risultati attesi."""
    cartella_html = tmp_path / "html_foods"
    cartella_output = tmp_path / "food_data"
    cartella_html.mkdir()

    alimenti = (
        {
            "codice": "000001",
            "nome": "Alimento di prova uno",
            "campi": {
                "Codice Alimento": "000001",
                "Categoria": "Cereali",
            },
            "langual": {
                "PRODOTTO A BASE DI CEREALI": "A0125",
            },
        },
        {
            "codice": "000002",
            "nome": "Alimento di prova due",
            "campi": {
                "Codice Alimento": "000002",
                "Categoria": "Frutta",
            },
            "langual": {
                "FRUTTA INTERA": "B1234",
            },
        },
    )

    for alimento in alimenti:
        righe = "".join(
            f"<tr><td>{chiave}</td><td>{valore}</td></tr>"
            for chiave, valore in alimento["campi"].items()
        )
        elementi_langual = "".join(
            f'<i class="postag" data-content="{descrizione}">'
            f"| {codice}</i>"
            for descrizione, codice in alimento["langual"].items()
        )
        html = f"""
        <html>
          <body>
            <table class="tablesorter">
              <tr><th colspan="2">
                <h1 class="article-title">{alimento['nome']}</h1>
              </th></tr>
              {righe}
            </table>
            <div class="langual">{elementi_langual}</div>
          </body>
        </html>
        """
        percorso_html = cartella_html / f"{alimento['codice']}.html"
        percorso_html.write_text(html, encoding="utf-8")

    return {
        "codici": [alimento["codice"] for alimento in alimenti],
        "alimenti_attesi": [
            {
                "nome_alimento": alimento["nome"],
                **alimento["campi"],
            }
            for alimento in alimenti
        ],
        "langual_atteso": {
            alimento["codice"]: alimento["langual"]
            for alimento in alimenti
        },
        "cartella_html": cartella_html,
        "cartella_output": cartella_output,
    }
