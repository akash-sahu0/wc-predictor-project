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
sys.path.append(os.path.join(os.path.dirname(__file__), "../data"))
from predict import predict, load_params
from upset_score import upset_score
from injuries_manual import get_lambda_adjustments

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
        adjustments = get_lambda_adjustments(req.home_team, req.away_team)
        probs = predict(req.home_team, req.away_team, params, adjustments)
        upsets = upset_score(probs, req.home_rank, req.away_rank)
        return {**probs, **upsets, "injury_notes": adjustments["notes"]}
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


@app.get("/ev")
def get_ev_opportunities():
    import requests as req_lib
    import os
    from dotenv import load_dotenv
    load_dotenv()

    params = get_params()
    ODDS_API_KEY = os.getenv("ODDS_API_KEY")
    SPORT = "soccer_fifa_world_cup"

    try:
        r = req_lib.get(
            f"https://api.the-odds-api.com/v4/sports/{SPORT}/odds",
            params={"apiKey": ODDS_API_KEY, "regions": "us,uk", "markets": "h2h", "oddsFormat": "decimal"}
        )
        games = r.json()
        if isinstance(games, dict):
            return {"opportunities": [], "error": games.get("message")}
    except Exception as e:
        return {"opportunities": [], "error": str(e)}

    opportunities = []
    for game in games:
        home_team = game["home_team"]
        away_team = game["away_team"]
        all_home, all_draw, all_away = [], [], []
        for bm in game.get("bookmakers", []):
            for market in bm["markets"]:
                if market["key"] != "h2h":
                    continue
                for outcome in market["outcomes"]:
                    if outcome["name"] == home_team:
                        all_home.append(outcome["price"])
                    elif outcome["name"] == away_team:
                        all_away.append(outcome["price"])
                    else:
                        all_draw.append(outcome["price"])
        if not all_home or not all_away:
            continue
        avg_home = sum(all_home)/len(all_home)
        avg_draw = sum(all_draw)/len(all_draw) if all_draw else 3.5
        avg_away = sum(all_away)/len(all_away)
        h_raw,d_raw,a_raw = 1/avg_home,1/avg_draw,1/avg_away
        total = h_raw+d_raw+a_raw
        implied_home,implied_draw,implied_away = h_raw/total,d_raw/total,a_raw/total
        try:
            if params:
                model = predict(home_team, away_team, params)
            else:
                raise Exception()
            model_home,model_draw,model_away = model["home_win"],model["draw"],model["away_win"]
        except:
            model_home,model_draw,model_away = implied_home,implied_draw,implied_away
        ev_home = round((model_home*avg_home)-1,4)
        ev_draw = round((model_draw*avg_draw)-1,4)
        ev_away = round((model_away*avg_away)-1,4)
        def kelly(prob,odds):
            b=odds-1; q=1-prob; k=(b*prob-q)/b
            return round(max(0,k*0.25),4)
        bets = []
        if ev_home>0.03:
            bets.append({"outcome":f"{home_team} win","odds":round(avg_home,2),"model_prob":round(model_home,4),"implied_prob":round(implied_home,4),"ev":ev_home,"kelly_pct":kelly(model_home,avg_home)})
        if ev_draw>0.03:
            bets.append({"outcome":"Draw","odds":round(avg_draw,2),"model_prob":round(model_draw,4),"implied_prob":round(implied_draw,4),"ev":ev_draw,"kelly_pct":kelly(model_draw,avg_draw)})
        if ev_away>0.03:
            bets.append({"outcome":f"{away_team} win","odds":round(avg_away,2),"model_prob":round(model_away,4),"implied_prob":round(implied_away,4),"ev":ev_away,"kelly_pct":kelly(model_away,avg_away)})
        if bets:
            opportunities.append({"home_team":home_team,"away_team":away_team,"commence_time":game["commence_time"],"bets":bets})
    return {"opportunities": opportunities}
