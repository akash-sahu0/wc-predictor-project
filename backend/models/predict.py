"""
Generate W/D/L probabilities for any home vs away matchup.
Loads trained team_params.json, computes expected goals (lambdas),
then runs the Poisson model.

Usage:
  python predict.py "Brazil" "Argentina"
  → {'home_team': 'Brazil', 'away_team': 'Argentina', 'home_win': 0.42, ...}
"""
import json
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(__file__))
from poisson_model import predict_match

PARAMS_PATH = os.path.join(os.path.dirname(__file__), "../../data/processed/team_params.json")


def load_params(path: str = PARAMS_PATH) -> dict:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"team_params.json not found at {path}\n"
            "Run: python backend/models/train.py first"
        )
    with open(path) as f:
        return json.load(f)


def get_lambdas(home_team: str, away_team: str, params: dict) -> tuple[float, float]:
    """
    Compute expected goals for each team using trained strength parameters.
    Falls back to league-average attack/defense for unknown teams.
    """
    meta = params["__meta__"]
    home = params.get(home_team, {"attack": 0.0, "defense": 0.0})
    away = params.get(away_team, {"attack": 0.0, "defense": 0.0})

    lam_home = np.exp(
        meta["intercept"] + meta["home_advantage"]
        + home["attack"] - away["defense"]
    )
    lam_away = np.exp(
        meta["intercept"]
        + away["attack"] - home["defense"]
    )
    return float(lam_home), float(lam_away)


def predict(home_team: str, away_team: str, params=None, adjustments=None) -> dict:
    """
    Full match prediction.
    Returns: home_win, draw, away_win (probabilities), top_scorelines, lambdas.
    """
    if params is None:
        params = load_params()

    lam_home, lam_away = get_lambdas(home_team, away_team, params)
    if adjustments:
        lam_home *= adjustments.get("home_multiplier", 1.0)
        lam_away *= adjustments.get("away_multiplier", 1.0)
    result = predict_match(lam_home, lam_away)
    result["home_team"] = home_team
    result["away_team"] = away_team

    # Warn if either team was unseen during training
    if home_team not in params:
        result["home_team_unseen"] = True
    if away_team not in params:
        result["away_team_unseen"] = True

    return result


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python predict.py <home_team> <away_team>")
        sys.exit(1)
    home, away = sys.argv[1], sys.argv[2]
    result = predict(home, away)
    print(json.dumps(result, indent=2))
