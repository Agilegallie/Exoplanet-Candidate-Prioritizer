"""Archive case plotting."""

from __future__ import annotations

from typing import Literal

import lightkurve as lk
import numpy as np

from app.config import DEFAULT_FOLD_PERIOD, SHAP_TOP_N
from app.services.archive import archive_store, sanitize_feature_name
from app.services.plotting import plot_folded, plot_lightcurve, plot_shap_bars


def render_archive_plot(index: int, view: Literal["global", "folded", "shap"]) -> tuple[str, str]:
    if view == "global":
        flux = np.array(archive_store.flux_series(index), dtype=float)
        time = np.arange(len(flux))
        image = plot_lightcurve(time, flux, f"Global Light Curve — Case {index}")
        return image, f"Global View: {index}"

    if view == "folded":
        flux = np.array(archive_store.flux_series(index), dtype=float)
        metadata = archive_store.metadata_for(index)
        period = metadata.orbital_period_days or DEFAULT_FOLD_PERIOD
        time = np.arange(len(flux))
        image = plot_folded(time, flux, period, f"Folded Light Curve — P={period:.2f} d")
        return image, f"Folded View: {index}"

    features = archive_store.shap_features(index, top_n=SHAP_TOP_N)
    labels = [sanitize_feature_name(name) for name, _ in reversed(features)]
    values = [value for _, value in reversed(features)]
    image = plot_shap_bars(labels, values, f"Top {SHAP_TOP_N} SHAP Features — Case {index}")
    return image, f"SHAP Values: {index}"
