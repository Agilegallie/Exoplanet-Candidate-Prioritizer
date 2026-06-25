"""Shared matplotlib plotting utilities."""

from __future__ import annotations

import base64
import io
from typing import Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def figure_to_base64(fig: plt.Figure) -> str:
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=140, bbox_inches="tight", facecolor="#0b1020")
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("ascii")


def style_axes(ax: plt.Axes, title: str) -> None:
    ax.set_facecolor("#0b1020")
    ax.figure.patch.set_facecolor("#0b1020")
    ax.set_title(title, color="#e8edf7", fontsize=14, pad=12)
    ax.tick_params(colors="#9aa8c7")
    for spine in ax.spines.values():
        spine.set_color("#2a3555")
    ax.grid(True, alpha=0.2, color="#4a5a80")


def plot_lightcurve(time: np.ndarray, flux: np.ndarray, title: str, color: str = "#5ec8ff") -> str:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(time, flux, color=color, linewidth=0.9)
    style_axes(ax, title)
    ax.set_xlabel("Time (days)", color="#9aa8c7")
    ax.set_ylabel("Normalized flux", color="#9aa8c7")
    return figure_to_base64(fig)


def plot_folded(time: np.ndarray, flux: np.ndarray, period: float, title: str) -> str:
    phase = np.mod(time, period) / period
    order = np.argsort(phase)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(phase[order], flux[order], ".", color="#7cf7c4", markersize=2, alpha=0.8)
    style_axes(ax, title)
    ax.set_xlabel("Phase", color="#9aa8c7")
    ax.set_ylabel("Normalized flux", color="#9aa8c7")
    return figure_to_base64(fig)


def plot_shap_bars(labels: list[str], values: list[float], title: str) -> str:
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(labels, values, color="#ffb347")
    style_axes(ax, title)
    ax.set_xlabel("SHAP impact", color="#9aa8c7")
    for bar, value in zip(ax.patches, values):
        ax.text(bar.get_width() + 0.01, bar.get_y() + bar.get_height() / 2, f"{value:.2f}", va="center", color="#e8edf7", fontsize=9)
    return figure_to_base64(fig)
