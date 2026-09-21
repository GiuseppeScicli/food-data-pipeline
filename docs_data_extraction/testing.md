# Test automatici

## Organizzazione

```text
tests/data_extraction/
├── conftest.py
├── test_main.py
├── extraction_phases/
│   ├── test_import_html_alimenti.py
│   ├── test_import_anagrafica_alimenti.py
│   ├── test_import_composizione_alimenti.py
│   └── test_version_comparison.py
└── extraction_procedure/
    └── test_pipeline.py
```

`conftest.py` contiene dati, HTML simulati, DataFrame e scenari filesystem. I
file `test_*.py` contengono le funzioni di test. Ogni gruppo di fixture è
commentato con la funzione o lo scenario cui è dedicato.

I test non dipendono dal sito CREA: le risposte HTTP sono simulate e tutti i
file temporanei vengono creati tramite `tmp_path`.

## Esecuzione completa

Dalla root del repository:

```powershell
python -m pytest
```

Output compatto:

```powershell
python -m pytest -q
```

## Esecuzione per area

HTML e catalogo:

```powershell
python -m pytest tests\data_extraction\extraction_phases\test_import_html_alimenti.py
```

Anagrafiche:

```powershell
python -m pytest tests\data_extraction\extraction_phases\test_import_anagrafica_alimenti.py
```

Composizioni:

```powershell
python -m pytest tests\data_extraction\extraction_phases\test_import_composizione_alimenti.py
```

Confronto versioni:

```powershell
python -m pytest tests\data_extraction\extraction_phases\test_version_comparison.py
```

Orchestrazione:

```powershell
python -m pytest tests\data_extraction\extraction_procedure\test_pipeline.py
```

CLI:

```powershell
python -m pytest tests\data_extraction\test_main.py
```

## Esecuzione di un singolo test

```powershell
python -m pytest tests\data_extraction\extraction_procedure\test_pipeline.py::test_esegui_pipeline_limitata_coordina_lo_stesso_sottoinsieme
```

## Aree coperte

La suite verifica:

- validazione e hashing del catalogo;
- parsing e validazione della cache HTML;
- fallback offline e download simulati;
- anagrafiche e codici LanguaL;
- intestazioni, porzioni e righe nutrizionali;
- persistenza CSV/JSON e pubblicazione atomica;
- confronti tra dizionari, composizioni, HTML e snapshot;
- orchestrazione completa, baseline, interruzioni e limite;
- propagazione delle opzioni CLI.

## Nota sulle directory temporanee in ambienti protetti

In alcuni ambienti Windows controllati, `pytest` potrebbe non poter usare la
directory temporanea predefinita. È possibile indicarne una nella root:

```powershell
python -m pytest --basetemp=.test-tmp -p no:cacheprovider
```

La directory `.test-tmp` è temporanea e può essere rimossa dopo l'esecuzione.

