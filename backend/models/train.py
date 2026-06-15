"""
Train Poisson model on historical World Cup data.

Estimates per-team attack and defense strength parameters by maximizing
the log-likelihood of observed scorelines under the Poisson model.

Output: data/processed/team_params.json
Schema:
{
  "Brazil": {"attack": 0.42, "defense": -0.18},
  "Germany": {"attack": 0.31, "defense": 0.05},
  ...
  "__meta__": {"home_advantage": 0.12, "intercept": 0.08}
}
"""
import pandas as pd
import numpy as np
import json
import os
import sys
from scipy.optimize import minimize

# Allow imports from models/
sys.path.append(os.path.dirname(__file__))

FEATURES_PATH = os.path.join(os.path.dirname(__file__), "../../data/processed/features.csv")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "../../data/processed/team_params.json")


def negative_log_likelihood(params: np.ndarray, matches: pd.DataFrame, teams: list[str]) -> float:
    """
    Negative log-likelihood of observed scorelines under the Poisson model.
    Minimizing this = maximizing likelihood = finding best-fit team strengths.
    """
    n = len(teams)
    team_idx = {t: i for i, t in enumerate(teams)}
    attack  = params[:n]
    defense = params[n:2*n]
    home_adv  = params[2*n]
    intercept = params[2*n + 1]

    ll = 0.0
    for _, row in matches.iterrows():
        ht = row["home_team"]
        at = row["away_team"]
        if ht not in team_idx or at not in team_idx:
            continue

        lam_h = np.exp(intercept + home_adv + attack[team_idx[ht]] - defense[team_idx[at]])
        lam_a = np.exp(intercept + attack[team_idx[at]] - defense[team_idx[ht]])

        # Poisson log-likelihood: k*log(lambda) - lambda (ignoring factorial term)
        ll += int(row["home_goals"]) * np.log(max(lam_h, 1e-6)) - lam_h
        ll += int(row["away_goals"]) * np.log(max(lam_a, 1e-6)) - lam_a

    return -ll  # minimize negative LL = maximize LL


def train(features_path: str = FEATURES_PATH, output_path: str = OUTPUT_PATH) -> dict:
    if not os.path.exists(features_path):
        print(f"❌ Features not found at {features_path}")
        print("   Run: python backend/data/merge_features.py first")
        return {}

    df = pd.read_csv(features_path)
    teams = sorted(set(df["home_team"]) | set(df["away_team"]))
    n = len(teams)
    print(f"Training on {len(df)} matches, {n} teams...")

    # Initial params: zeros (all teams start equal)
    x0 = np.zeros(2 * n + 2)

    result = minimize(
        negative_log_likelihood,
        x0,
        args=(df, teams),
        method="L-BFGS-B",
        options={"maxiter": 1000, "ftol": 1e-9}
    )

    if not result.success:
        print(f"⚠️  Optimization warning: {result.message}")

    params = result.x.tolist()
    team_params = {
        t: {
            "attack":  round(float(params[i]),     4),
            "defense": round(float(params[i + n]), 4),
        }
        for i, t in enumerate(teams)
    }
    team_params["__meta__"] = {
        "home_advantage": round(float(params[2 * n]),     4),
        "intercept":      round(float(params[2 * n + 1]), 4),
        "n_matches":      len(df),
        "n_teams":        n,
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(team_params, f, indent=2)

    print(f"✅ Model trained. home_advantage={team_params['__meta__']['home_advantage']}")
    print(f"   Saved to {output_path}")
    return team_params


if __name__ == "__main__":
    train()
