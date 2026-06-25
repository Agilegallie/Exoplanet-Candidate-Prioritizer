# Exoplanet Candidate Prioritizer

**Live TESS vetting · Habitability scoring · SETI prioritization · Roman-ready**

Independent project by [Agilegallie](https://github.com/Agilegallie) — separate from the NASA Space Apps reference fork ([Exoplanet-Vetting-Tool](https://github.com/Agilegallie/Exoplanet-Vetting-Tool)).

Built to vet exoplanet candidates that may host life, with live data from TESS today and a pipeline designed for the **Nancy Grace Roman Space Telescope** launching August 2026.

## Features

| Mode | Description |
|------|-------------|
| **Live TESS** | Fetch real light curves from MAST, detect transits via BLS, estimate planet radius, score habitability |
| **ML Archive** | Demo cases from Malik et al. (2020) with XGBoost confidence + SHAP explainability |

Both modes produce SETI priority rankings and plain-language vetting narratives.

## Quick start

```bash
git clone https://github.com/Agilegallie/Exoplanet-Candidate-Prioritizer.git
cd Exoplanet-Candidate-Prioritizer
./run.sh
```

Open [http://localhost:8000](http://localhost:8000) and search a TIC ID (e.g. `TOI-700` or `150428135`).

## TESS API

```
GET /api/tess/analyze?q=TOI-700       # Full analysis
GET /api/tess/plot?q=TOI-700&view=folded
GET /api/tess/featured                # Quick-access targets
```

## Roman Space Telescope

Roman launches **August 30, 2026** and is expected to discover 100,000+ transiting exoplanets. This tool's prioritization framework — transit confidence, habitable zone scoring, planet type classification — is designed to scale from TESS to Roman's data flood.

## SETI handoff

Helps researchers:
1. Validate transit signals with interpretable metrics
2. Prioritize rocky habitable-zone worlds
3. Generate vetting narratives for follow-up proposals

## Relation to other repos

| Repo | Purpose |
|------|---------|
| `Exoplanet-Vetting-Tool` | NASA Space Apps 2025 reference fork |
| **`Exoplanet-Candidate-Prioritizer`** | **This project — live TESS + SETI + Roman-ready** |

## License

MIT — see LICENSE file.
