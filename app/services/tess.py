"""Live TESS light curve fetch, period detection, and candidate analysis."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal, Optional

import lightkurve as lk
import numpy as np
from astroquery.mast import Catalogs

from app.config import FEATURED_TESS_TARGETS
from app.models import CandidateMetadata, TessAnalysis, TessSearchResult, TessTargetInfo
from app.services.habitability import score_candidate
from app.services.orbit import bls_snr_to_confidence, estimate_planet_radius_rearth
from app.services.plotting import plot_folded, plot_lightcurve
from app.services.summary import build_tess_narrative


@dataclass
class _TessSession:
    tic_id: str
    target_name: str
    lightcurve: object
    sectors: list[int]
    cadence: str
    period_days: float
    bls_snr: float
    transit_depth: float


_cache: dict[str, _TessSession] = {}


def normalize_tic_id(query: str) -> str:
    raw = query.strip().lower()
    if raw in FEATURED_TESS_TARGETS:
        return FEATURED_TESS_TARGETS[raw]
    compact = raw.replace(" ", "-")
    if compact in FEATURED_TESS_TARGETS:
        return FEATURED_TESS_TARGETS[compact]

    cleaned = raw.replace("tic", "").replace("-", " ").strip()
    if cleaned in FEATURED_TESS_TARGETS:
        return FEATURED_TESS_TARGETS[cleaned]

    digits = re.sub(r"\D", "", query)
    if not digits:
        raise ValueError(f"Could not parse TIC ID from '{query}'")
    return str(int(digits))


def search_tess_targets(query: str) -> TessSearchResult:
    tic_id = normalize_tic_id(query)
    label = _featured_label(tic_id) or f"TIC {tic_id}"
    return TessSearchResult(query=query, tic_id=tic_id, label=label)


def list_featured_targets() -> list[TessTargetInfo]:
    results = []
    for label, tic_id in FEATURED_TESS_TARGETS.items():
        results.append(TessTargetInfo(tic_id=tic_id, label=label.upper(), sectors=0))
    return results


def _featured_label(tic_id: str) -> Optional[str]:
    for label, featured_id in FEATURED_TESS_TARGETS.items():
        if featured_id == tic_id:
            return label.upper()
    return None


def _query_tic_catalog(tic_id: str) -> dict:
    defaults = {
        "teff": 5500.0,
        "radius": 1.0,
        "mass": 1.0,
        "distance": None,
        "name": f"TIC {tic_id}",
    }
    try:
        table = Catalogs.query_object(f"TIC {tic_id}", radius=0.001, catalog="TIC")
        if len(table) == 0:
            return defaults
        row = table[0]
        return {
            "teff": float(row["Teff"]) if row["Teff"] else defaults["teff"],
            "radius": float(row["rad"]) if row["rad"] else defaults["radius"],
            "mass": float(row["mass"]) if row["mass"] else defaults["radius"] ** 0.8,
            "distance": float(row["d"]) if row["d"] else None,
            "name": f"TIC {tic_id}",
        }
    except Exception:
        return defaults


def _fetch_lightcurve(tic_id: str):
    search = lk.search_lightcurve(f"TIC {tic_id}", mission="TESS", author="SPOC")
    if len(search) == 0:
        search = lk.search_lightcurve(f"TIC {tic_id}", mission="TESS")
    if len(search) == 0:
        raise ValueError(f"No TESS light curves found for TIC {tic_id}")

    max_sectors = 4
    subset = search[-max_sectors:] if len(search) > max_sectors else search

    downloaded = []
    for item in subset:
        try:
            downloaded.append(item.download())
        except Exception:
            continue

    if not downloaded:
        raise ValueError(f"Unable to download TESS data for TIC {tic_id}")

    lc = lk.LightCurveCollection(downloaded).stitch().remove_nans().normalize()
    sectors = list(range(1, len(downloaded) + 1))
    cadence = "SPOC" if "SPOC" in str(subset[0].author) else "TESS"
    return lc, sectors, cadence


def _run_bls(lc) -> tuple[float, float, float]:
    time = np.asarray(lc.time.value)
    flux = np.asarray(lc.flux.value)

    if len(time) > 12000:
        step = max(len(time) // 12000, 1)
        time = time[::step]
        flux = flux[::step]

    bls_lc = lk.LightCurve(time=time, flux=flux)
    time_span = float(time.max() - time.min())
    max_period = min(max(time_span * 0.8, 1.5), 45.0)
    pg = bls_lc.to_periodogram(
        method="bls",
        minimum_period=0.5,
        maximum_period=max_period,
        frequency_factor=3.0,
    )
    period = float(pg.period_at_max_power.value)
    power = np.asarray(pg.power)
    snr = float(pg.max_power / np.median(power)) if len(power) else 0.0

    folded = lc.fold(period=period)
    depth = float(1.0 - np.min(folded.flux.value))
    return period, snr, depth


def _load_session(tic_id: str) -> _TessSession:
    if tic_id in _cache:
        return _cache[tic_id]

    lc, sectors, cadence = _fetch_lightcurve(tic_id)
    period, snr, depth = _run_bls(lc)
    catalog = _query_tic_catalog(tic_id)
    label = _featured_label(tic_id) or catalog["name"]

    session = _TessSession(
        tic_id=tic_id,
        target_name=label,
        lightcurve=lc,
        sectors=sectors,
        cadence=cadence,
        period_days=period,
        bls_snr=snr,
        transit_depth=depth,
    )
    _cache[tic_id] = session
    return session


def analyze_tess_target(query: str) -> TessAnalysis:
    tic_id = normalize_tic_id(query)
    session = _load_session(tic_id)
    catalog = _query_tic_catalog(tic_id)

    confidence = bls_snr_to_confidence(session.bls_snr)
    radius = estimate_planet_radius_rearth(session.transit_depth, catalog["radius"])
    radius = max(0.6, min(radius, 12.0))

    metadata = CandidateMetadata(
        name=session.target_name,
        tic_id=f"TIC {tic_id}",
        stellar_teff_k=round(catalog["teff"], 1),
        stellar_radius_rsun=round(catalog["radius"], 3),
        stellar_mass_msun=round(catalog["mass"], 3),
        orbital_period_days=round(session.period_days, 3),
        planet_radius_rearth=round(radius, 2),
        distance_pc=round(catalog["distance"], 1) if catalog["distance"] else None,
    )

    habitability = score_candidate(metadata, confidence)
    narrative = build_tess_narrative(
        metadata,
        habitability,
        session.bls_snr,
        session.period_days,
        session.sectors,
    )

    return TessAnalysis(
        tic_id=tic_id,
        target_name=session.target_name,
        sectors_observed=session.sectors,
        cadence=session.cadence,
        metadata=metadata,
        habitability=habitability,
        detected_period_days=round(session.period_days, 3),
        bls_snr=round(session.bls_snr, 2),
        transit_depth_ppm=round(session.transit_depth * 1e6, 1),
        estimated_radius_rearth=round(radius, 2),
        narrative=narrative,
    )


def render_tess_plot(query: str, view: Literal["global", "folded"]) -> tuple[str, str]:
    tic_id = normalize_tic_id(query)
    session = _load_session(tic_id)
    lc = session.lightcurve
    time = np.asarray(lc.time.value)
    flux = np.asarray(lc.flux.value)

    if view == "global":
        image = plot_lightcurve(time, flux, f"TESS Light Curve — {session.target_name}")
        return image, f"TESS Global: {session.target_name}"

    image = plot_folded(time, flux, session.period_days, f"TESS Folded — P={session.period_days:.2f} d")
    return image, f"TESS Folded: {session.target_name}"
