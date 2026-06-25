from __future__ import annotations

import math


def orbital_distance_au(period_days: float, stellar_mass_msun: float) -> float:
    return ((period_days / 365.25) ** 2 * stellar_mass_msun) ** (1 / 3)


def estimate_planet_radius_rearth(
    transit_depth: float,
    stellar_radius_rsun: float,
    solar_radius_rearth: float = 109.2,
) -> float:
    """Estimate Rp from transit depth assuming Rp << Rs."""
    depth = max(transit_depth, 1e-6)
    rp_rsun = stellar_radius_rsun * math.sqrt(depth)
    return rp_rsun * solar_radius_rearth


def bls_snr_to_confidence(snr: float) -> float:
    if snr >= 12:
        return 0.97
    if snr >= 8:
        return 0.9
    if snr >= 5:
        return 0.75
    if snr >= 3:
        return 0.55
    return max(0.2, snr / 10)
