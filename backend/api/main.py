"""
FastAPI server — exposes match prediction endpoints to the React dashboard.

Endpoints:
  GET  /health              → server status
  POST /predict             → W/D/L probs + upset score for a single matchup
  GET  /fixtures            → upcoming WC 2026 fixtures with pre-computed predictions
  GET  /teams               → list of all teams with trained parameters
"""
import os
import sys
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.append(os.path.join(os.path.dirname(__file__), "../models"))
from predict import predict, load_params
from upset_score import upset_score

app = FastAPI(
    title="World Cup Predictor API",
    description="Poisson regression model for WC 2026 match predictions",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load params once at startup
_params = None

def get_params():
    global _params
    if _params is None:
        try:
            _params = load_params()
        except FileNotFoundError:
            return None
    return _params


class MatchRequest(BaseModel):
    home_team: str
    away_team: str
    home_rank: int = 50
    away_rank: int = 50


# WC 2026 group stage fixtures (subset — expand as schedule releases)
WC_2026_FIXTURES = [
    {"home_team": "USA",       "away_team": "Mexico",    "home_rank": 14, "away_rank": 15, "stage": "Group Stage", "group": "A"},
    {"home_team": "Brazil",    "away_team": "Argentina", "home_rank": 5,  "away_rank": 1,  "stage": "Group Stage", "group": "B"},
    {"home_team": "France",    "away_team": "England",   "home_rank": 2,  "away_rank": 4,  "stage": "Group Stage", "group": "C"},
    {"home_team": "Germany",   "away_team": "Spain",     "home_rank": 15, "away_rank": 8,  "stage": "Group Stage", "group": "D"},
    {"home_team": "Portugal",  "away_team": "Morocco",   "home_rank": 6,  "away_rank": 12, "stage": "Group Stage", "group": "E"},
    {"home_team": "Japan",     "away_team": "Germany",   "home_rank": 20, "away_rank": 15, "stage": "Group Stage", "group": "D"},
    {"home_team": "Argentina", "away_team": "Poland",    "home_rank": 1,  "away_rank": 24, "stage": "Group Stage", "group": "B"},
    {"home_team": "England",   "away_team": "Iran",      "home_rank": 4,  "away_rank": 25, "stage": "Group Stage", "group": "C"},
]


@app.get("/health")
def health():
    params = get_params()
    return {
        "status": "ok",
        "model_loaded": params is not None,
        "n_teams": len(params) - 1 if params else 0  # -1 for __meta__
    }


@app.post("/predict")
def predict_match(req: MatchRequest):
    params = get_params()
    if params is None:
        raise HTTPException(
            status_code=503,
            detail="Model not trained yet. Run: python backend/models/train.py"
        )
    try:
        probs = predict(req.home_team, req.away_team, params)
        upsets = upset_score(probs, req.home_rank, req.away_rank)
        return {**probs, **upsets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fixtures")
def get_fixtures():
    params = get_params()
    results = []
    for fixture in WC_2026_FIXTURES:
        f = dict(fixture)
        if params:
            try:
                probs = predict(fixture["home_team"], fixture["away_team"], params)
                upsets = upset_score(probs, fixture["home_rank"], fixture["away_rank"])
                f = {**f, **probs, **upsets}
            except Exception:
                pass  # Return fixture without prediction if team not in model
        results.append(f)
    return {"fixtures": results}


@app.get("/teams")
def get_teams():
    params = get_params()
    if params is None:
        return {"teams": []}
    teams = [
        {"team": k, **v}
        for k, v in params.items()
        if k != "__meta__"
    ]
    return {"teams": sorted(teams, key=lambda x: x["attack"], reverse=True)}
