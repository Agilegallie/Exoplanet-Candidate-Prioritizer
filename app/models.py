from __future__ import annotations

import math
from typing import Literal, Optional

from pydantic import BaseModel, Field


class CandidateMetadata(BaseModel):
    name: str
    tic_id: Optional[str] = None
    stellar_teff_k: float = Field(ge=2000, le=10000)
    stellar_radius_rsun: float = Field(ge=0.1, le=10)
    stellar_mass_msun: float = Field(ge=0.05, le=5)
    orbital_period_days: float = Field(ge=0.1)
    planet_radius_rearth: float = Field(ge=0.5, le=20)
    distance_pc: Optional[float] = Field(default=None, ge=0)


class HabitabilityScore(BaseModel):
    transit_confidence: float
    hz_status: Literal["in_habitable_zone", "inner", "outer", "unknown"]
    hz_score: float = Field(ge=0, le=1)
    planet_type: Literal["rocky", "super_earth", "mini_neptune", "gas_giant", "unknown"]
    habitability_index: float = Field(ge=0, le=100)
    seti_priority: Literal["high", "medium", "low"]
    hz_inner_au: Optional[float] = None
    hz_outer_au: Optional[float] = None
    orbital_distance_au: Optional[float] = None


class ShapFeature(BaseModel):
    feature: str
    value: float


class ArchiveCandidateSummary(BaseModel):
    index: int
    total_cases: int
    metadata: CandidateMetadata
    habitability: HabitabilityScore
    shap_features: list[ShapFeature]
    narrative: str
    source: Literal["archive"] = "archive"


class PlotResponse(BaseModel):
    image_base64: str
    title: str
    view: Literal["global", "folded", "shap"]


class TessTargetInfo(BaseModel):
    tic_id: str
    label: str
    sectors: int


class TessAnalysis(BaseModel):
    tic_id: str
    target_name: str
    sectors_observed: list[int]
    cadence: str
    metadata: CandidateMetadata
    habitability: HabitabilityScore
    detected_period_days: float
    bls_snr: float
    transit_depth_ppm: float
    estimated_radius_rearth: float
    narrative: str
    source: Literal["tess"] = "tess"


class TessSearchResult(BaseModel):
    query: str
    tic_id: str
    label: str
