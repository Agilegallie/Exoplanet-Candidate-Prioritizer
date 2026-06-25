from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT_DIR / "data"
STATIC_DIR = ROOT_DIR / "static"

CASE_LC_PATH = DATA_DIR / "case_interest_lc.pkl"
SHAP_PATH = DATA_DIR / "predicted_planets_shaps.pkl"
METADATA_PATH = DATA_DIR / "candidate_metadata.json"

DEFAULT_FOLD_PERIOD = 500.0
SHAP_TOP_N = 10

# Well-known TESS targets for quick lookup
FEATURED_TESS_TARGETS = {
    "toi-700": "150428135",
    "trappist-1": "278892590",
    "lhs-1140": "98796344",
    "k2-18": "233304214",
    "pi-men": "261136679",
}
