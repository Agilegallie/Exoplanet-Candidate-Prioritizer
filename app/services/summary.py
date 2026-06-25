"""Generate plain-language vetting summaries."""

from __future__ import annotations

from app.models import CandidateMetadata, HabitabilityScore, ShapFeature


def _hz_label(status: str) -> str:
    return {
        "in_habitable_zone": "inside the conservative habitable zone",
        "inner": "interior to the habitable zone (likely too hot)",
        "outer": "exterior to the habitable zone (likely too cold)",
        "unknown": "habitable zone status unknown",
    }[status]


def _planet_label(planet_type: str) -> str:
    return {
        "rocky": "rocky Earth-sized",
        "super_earth": "super-Earth",
        "mini_neptune": "mini-Neptune",
        "gas_giant": "gas-dominated",
        "unknown": "unclassified",
    }[planet_type]


def _priority_note(priority: str) -> str:
    return {
        "high": "Recommended for SETI follow-up and detailed spectroscopic characterization.",
        "medium": "Warrants further vetting and comparison against known false-positive populations.",
        "low": "Lower priority for life-focused follow-up, but still useful for transit validation.",
    }[priority]


def build_archive_narrative(
    metadata: CandidateMetadata,
    habitability: HabitabilityScore,
    shap_features: list[ShapFeature],
) -> str:
    top_feature = shap_features[0].feature if shap_features else "transit morphology"
    return (
        f"{metadata.name} is a {_planet_label(habitability.planet_type)} candidate orbiting a "
        f"{metadata.stellar_teff_k:.0f} K star every {metadata.orbital_period_days:.1f} days. "
        f"The ML model assigns {habitability.transit_confidence:.1%} transit confidence, with "
        f"\"{top_feature}\" as the strongest explanatory feature. The planet orbits at "
        f"{habitability.orbital_distance_au:.3f} AU — {_hz_label(habitability.hz_status)} "
        f"({habitability.hz_inner_au:.3f}–{habitability.hz_outer_au:.3f} AU). "
        f"Habitability index: {habitability.habitability_index}/100. {_priority_note(habitability.seti_priority)}"
    )


def build_tess_narrative(
    metadata: CandidateMetadata,
    habitability: HabitabilityScore,
    bls_snr: float,
    detected_period_days: float,
    sectors: list[int],
) -> str:
    return (
        f"Live TESS analysis for {metadata.name} ({metadata.tic_id}) across "
        f"{len(sectors)} sector(s). Box Least Squares detected a {detected_period_days:.2f}-day signal "
        f"at SNR {bls_snr:.1f}, yielding {habitability.transit_confidence:.1%} transit confidence. "
        f"Estimated {_planet_label(habitability.planet_type)} at {habitability.orbital_distance_au:.3f} AU — "
        f"{_hz_label(habitability.hz_status)}. Habitability index: {habitability.habitability_index}/100. "
        f"{_priority_note(habitability.seti_priority)} "
        f"Pipeline is Roman Space Telescope-ready: the same prioritization framework will apply to "
        f"Roman microlensing and transit discoveries from 2026 onward."
    )
