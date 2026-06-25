"""FastAPI application — archive vetting + live TESS integration."""

from __future__ import annotations

from typing import Any, Dict, Union

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.models import ArchiveCandidateSummary, PlotResponse, ShapFeature, TessAnalysis, TessSearchResult
from app.services.archive import archive_store
from app.services.habitability import score_candidate
from app.services.summary import build_archive_narrative
from app.services.tess import analyze_tess_target, list_featured_targets, render_tess_plot, search_tess_targets
from app.services.vetting import render_archive_plot

app = FastAPI(
    title="Exoplanet Candidate Prioritizer",
    description=(
        "Live TESS vetting with habitability scoring and SETI prioritization. "
        "Roman Space Telescope-ready pipeline for next-generation exoplanet discovery."
    ),
    version="1.0.0",
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health() -> Dict[str, Union[str, int]]:
    return {
        "status": "ok",
        "archive_cases": archive_store.case_count,
        "modes": "archive,tess",
    }


# --- Archive (demo ML cases) ---

@app.get("/api/archive/candidates")
def list_archive_candidates() -> Dict[str, Any]:
    items = []
    for index in range(archive_store.case_count):
        metadata = archive_store.metadata_for(index)
        confidence = archive_store.transit_confidence(index)
        habitability = score_candidate(metadata, confidence)
        items.append(
            {
                "index": index,
                "name": metadata.name,
                "featured": index < 5,
                "transit_confidence": habitability.transit_confidence,
                "habitability_index": habitability.habitability_index,
                "seti_priority": habitability.seti_priority,
                "planet_type": habitability.planet_type,
                "hz_status": habitability.hz_status,
            }
        )
    items.sort(key=lambda item: (not item["featured"], -item["habitability_index"], item["index"]))
    return {"total": archive_store.case_count, "candidates": items}


@app.get("/api/archive/candidates/{index}", response_model=ArchiveCandidateSummary)
def get_archive_candidate(index: int) -> ArchiveCandidateSummary:
    if index < 0 or index >= archive_store.case_count:
        raise HTTPException(status_code=404, detail="Candidate not found")

    metadata = archive_store.metadata_for(index)
    confidence = archive_store.transit_confidence(index)
    habitability = score_candidate(metadata, confidence)
    shap_features = [ShapFeature(feature=n, value=v) for n, v in archive_store.shap_features(index)]
    narrative = build_archive_narrative(metadata, habitability, shap_features)

    return ArchiveCandidateSummary(
        index=index,
        total_cases=archive_store.case_count,
        metadata=metadata,
        habitability=habitability,
        shap_features=shap_features,
        narrative=narrative,
    )


@app.get("/api/archive/candidates/{index}/plot", response_model=PlotResponse)
def get_archive_plot(index: int, view: str = "global") -> PlotResponse:
    if index < 0 or index >= archive_store.case_count:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if view not in {"global", "folded", "shap"}:
        raise HTTPException(status_code=400, detail="Invalid view")

    image_base64, title = render_archive_plot(index, view)  # type: ignore[arg-type]
    return PlotResponse(image_base64=image_base64, title=title, view=view)  # type: ignore[arg-type]


# --- Live TESS ---

@app.get("/api/tess/featured")
def tess_featured():
    return {"targets": [t.model_dump() for t in list_featured_targets()]}


@app.get("/api/tess/search", response_model=TessSearchResult)
def tess_search(q: str = Query(..., min_length=1)):
    try:
        return search_tess_targets(q)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/tess/analyze", response_model=TessAnalysis)
def tess_analyze(q: str = Query(..., min_length=1)):
    try:
        return analyze_tess_target(q)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"TESS data fetch failed: {exc}") from exc


@app.get("/api/tess/plot", response_model=PlotResponse)
def tess_plot(q: str = Query(..., min_length=1), view: str = "global"):
    if view not in {"global", "folded"}:
        raise HTTPException(status_code=400, detail="Invalid view for TESS")
    try:
        image_base64, title = render_tess_plot(q, view)  # type: ignore[arg-type]
        return PlotResponse(image_base64=image_base64, title=title, view=view)  # type: ignore[arg-type]
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"TESS plot failed: {exc}") from exc
