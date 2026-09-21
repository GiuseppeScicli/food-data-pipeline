"""Percorsi centralizzati degli output della pipeline CREA."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw" / "crea"
HTML_FOODS_DIR = RAW_DATA_DIR / "html_foods"

FOOD_LINKS_FILE = RAW_DATA_DIR / "links" / "food_links.json"
FOOD_LINKS_CODICI_INVALIDI = (
    RAW_DATA_DIR / "errors" / "food_links_codici_invalidi.json"
)
DOWNLOAD_ERRORS_FILE_HTML = (
    RAW_DATA_DIR / "errors" / "download_errors_html.json"
)

FOOD_DATA_DIR = RAW_DATA_DIR / "food_data"
FOODS_FILE = FOOD_DATA_DIR / "foods.csv"
FOOD_LANGUAL_FILE = FOOD_DATA_DIR / "food_langual.json"
FOOD_IMPORT_ERRORS_FILE = (
    RAW_DATA_DIR / "errors" / "food_import_errors.json"
)

COMPOSITION_DIR = RAW_DATA_DIR / "composition"
COMPOSITION_DATA_DIR = COMPOSITION_DIR / "data"
COMPOSITION_ERRORS_FILE = (
    RAW_DATA_DIR / "errors" / "composition_errors.json"
)

IMPORT_SUMMARY_FILE = RAW_DATA_DIR / "summary" / "import_summary.json"
VERSION_COMPARISON_FILE = RAW_DATA_DIR / "summary" / "version_comparison.json"
SNAPSHOTS_DIR = DATA_DIR / "snapshots" / "crea"
