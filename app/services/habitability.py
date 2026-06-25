"""Habitability and SETI priority scoring."""

from __future__ import annotations

import math

from app.models import CandidateMetadata, HabitabilityScore
from app.services.orbit import orbital_distance_au


def _stellar_luminosity(stellar_radius_rsun: float, stellar_teff_k: float) -> float:
    return stellar_radius_rsun**2 * (stellar_teff_k / 5778) ** 4


def _hz_boundaries(luminosity_lsun: float) -> tuple[float, float]:
    inner = math.sqrt(luminosity_lsun / 1.1)
    outer = math.sqrt(luminosity_lsun / 0.53)
    return inner, outer


def _planet_type(radius_rearth: float) -> str:
    if radius_rearth < 1.25:
        return "rocky"
    if radius_rearth < 2.0:
        return "super_earth"
    if radius_rearth < 4.0:
        return "mini_neptune"
    return "gas_giant"


def _hz_status(distance_au: float, inner: float, outer: float) -> str:
    if distance_au < inner:
        return "inner"
    if distance_au > outer:
        return "outer"
    return "in_habitable_zone"


def _hz_score(distance_au: float, inner: float, outer: float) -> float:
    if inner <= distance_au <= outer:
        center = (inner + outer) / 2
        half_width = (outer - inner) / 2
        return max(0.55, 1.0 - abs(distance_au - center) / half_width * 0.45)
    if distance_au < inner:
        return max(0.0, 1.0 - (inner - distance_au) / inner)
    return max(0.0, 1.0 - (distance_au - outer) / outer)


def _seti_priority(habitability_index: float, transit_confidence: float, planet_type: str) -> str:
    if habitability_index >= 70 and transit_confidence >= 0.85:
        return "high"
    if habitability_index >= 45 and transit_confidence >= 0.6:
        return "medium"
    if planet_type in {"rocky", "super_earth"} and transit_confidence >= 0.9:
        return "medium"
    return "low"


def score_candidate(metadata: CandidateMetadata, transit_confidence: float) -> HabitabilityScore:
    luminosity = _stellar_luminosity(metadata.stellar_radius_rsun, metadata.stellar_teff_k)
    inner, outer = _hz_boundaries(luminosity)
    distance = orbital_distance_au(metadata.orbital_period_days, metadata.stellar_mass_msun)
    hz_status = _hz_status(distance, inner, outer)
    hz_score = _hz_score(distance, inner, outer)
    planet_type = _planet_type(metadata.planet_radius_rearth)

    rocky_bonus = 1.0 if planet_type == "rocky" else 0.7 if planet_type == "super_earth" else 0.2
    teff_bonus = 1.0 if 4800 <= metadata.stellar_teff_k <= 6200 else 0.75

    habitability_index = round(
        100
        * (
            0.35 * min(transit_confidence, 1.0)
            + 0.35 * hz_score
            + 0.2 * rocky_bonus
            + 0.1 * teff_bonus
        ),
        1,
    )

    return HabitabilityScore(
        transit_confidence=round(transit_confidence, 4),
        hz_status=hz_status,
        hz_score=round(hz_score, 3),
        planet_type=planet_type,
        habitability_index=habitability_index,
        seti_priority=_seti_priority(habitability_index, transit_confidence, planet_type),
        hz_inner_au=round(inner, 4),
        hz_outer_au=round(outer, 4),
        orbital_distance_au=round(distance, 4),
    )
