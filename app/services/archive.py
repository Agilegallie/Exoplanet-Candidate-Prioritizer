"""Archive demo dataset (Malik et al. reference cases)."""

from __future__ import annotations

import json
import random
from typing import Optional

import pandas as pd

from app.config import CASE_LC_PATH, METADATA_PATH, SHAP_PATH
from app.models import CandidateMetadata


def sanitize_feature_name(name: str) -> str:
    cleaned = name.replace("Data__", "").replace('"', "").replace("_", " ")
    if len(cleaned) > 48:
        cleaned = cleaned[:45] + "..."
    return cleaned.title()


class ArchiveStore:
    def __init__(self) -> None:
        self._case_lc: Optional[pd.DataFrame] = None
        self._shaps: Optional[pd.DataFrame] = None
        self._metadata: Optional[list[CandidateMetadata]] = None

    @property
    def case_lc(self) -> pd.DataFrame:
        if self._case_lc is None:
            self._case_lc = pd.read_pickle(CASE_LC_PATH)
        return self._case_lc

    @property
    def shaps(self) -> pd.DataFrame:
        if self._shaps is None:
            self._shaps = pd.read_pickle(SHAP_PATH)
        return self._shaps

    @property
    def case_count(self) -> int:
        return len(self.case_lc)

    def transit_confidence(self, index: int) -> float:
        row = self.shaps.iloc[index]
        if "pred" in row.index:
            return float(row["pred"])
        return float(row.iloc[0])

    def shap_features(self, index: int, top_n: int = 10) -> list[tuple[str, float]]:
        row = self.shaps.iloc[index]
        features = row.drop(labels=["pred"], errors="ignore").sort_values(ascending=False)
        return [(str(name), float(value)) for name, value in features.head(top_n).items()]

    def flux_series(self, index: int) -> list[float]:
        return self.case_lc.iloc[index].astype(float).tolist()

    def metadata_for(self, index: int) -> CandidateMetadata:
        if self._metadata is None:
            self._metadata = self._load_metadata()
        return self._metadata[index]

    def _load_metadata(self) -> list[CandidateMetadata]:
        if METADATA_PATH.exists():
            payload = json.loads(METADATA_PATH.read_text())
            return [CandidateMetadata(**item) for item in payload]
        return [self._synthetic_metadata(i) for i in range(self.case_count)]

    def _synthetic_metadata(self, index: int) -> CandidateMetadata:
        rng = random.Random(index * 7919 + 42)
        return CandidateMetadata(
            name=f"EVT-{index:03d}",
            tic_id=f"TIC {100000000 + index}",
            stellar_teff_k=round(rng.uniform(3200, 6200), 1),
            stellar_radius_rsun=round(rng.uniform(0.6, 1.4), 3),
            stellar_mass_msun=round(rng.uniform(0.5, 1.2), 3),
            orbital_period_days=round(rng.uniform(8, 400), 2),
            planet_radius_rearth=round(rng.choice([rng.uniform(0.8, 1.4), rng.uniform(1.4, 2.2), rng.uniform(2.2, 4.0)]), 2),
            distance_pc=round(rng.uniform(20, 250), 1),
        )


archive_store = ArchiveStore()
