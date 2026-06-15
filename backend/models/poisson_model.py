"""
Poisson regression model for soccer match prediction.

Core idea:
- Model home/away goals as independent Poisson distributions
- lambda_home = exp(intercept + home_advantage + attack_home - defense_away)
- lambda_away = exp(intercept + attack_away - defense_home)
- Build full (MAX_GOALS x MAX_GOALS) scoreline probability matrix
- Sum over scorelines to derive W/D/L probabilities

Reference: Dixon & Coles (1997) "Modelling Association Football Scores"
"""
import numpy as np
from scipy.stats import poisson
from itertools import product

MAX_GOALS = 10  # Max goals to model per team (covers 99.9%+ of real matches)


def scoreline_matrix(lambda_home: float, lambda_away: float) -> np.ndarray:
    """
    Returns an (MAX_GOALS+1 x MAX_GOALS+1) matrix where entry [i][j]
    is the probability of home scoring i goals and away scoring j goals.
    """
    home_probs = np.array([poisson.pmf(g, lambda_home) for g in range(MAX_GOALS + 1)])
    away_probs = np.array([poisson.pmf(g, lambda_away) for g in range(MAX_GOALS + 1)])
    return np.outer(home_probs, away_probs)


def wdl_from_matrix(matrix: np.ndarray) -> dict:
    """
    Derive Win/Draw/Loss probabilities from a scoreline probability matrix.
    Home win = sum of P[i][j] where i > j
    Draw     = sum of P[i][j] where i == j
    Away win = sum of P[i][j] where i < j
    """
    n = matrix.shape[0]
    idx = list(range(n))
    home_win = sum(matrix[i, j] for i, j in product(idx, idx) if i > j)
    draw     = sum(matrix[i, j] for i, j in product(idx, idx) if i == j)
    away_win = sum(matrix[i, j] for i, j in product(idx, idx) if i < j)

    # Normalize to account for truncation at MAX_GOALS
    total = home_win + draw + away_win
    return {
        "home_win": round(home_win / total, 4),
        "draw":     round(draw / total, 4),
        "away_win": round(away_win / total, 4),
    }


def top_scorelines(matrix: np.ndarray, top_n: int = 5) -> list[dict]:
    """Return the N most likely scorelines with their probabilities."""
    n = matrix.shape[0]
    scored = [
        {"home_goals": i, "away_goals": j, "prob": round(matrix[i, j], 4)}
        for i, j in product(range(n), range(n))
    ]
    return sorted(scored, key=lambda x: x["prob"], reverse=True)[:top_n]


def predict_match(lambda_home: float, lambda_away: float) -> dict:
    """
    Full prediction for a match given expected goals (lambdas).
    Returns W/D/L probs, top scorelines, and raw lambdas.
    """
    matrix = scoreline_matrix(lambda_home, lambda_away)
    probs = wdl_from_matrix(matrix)
    return {
        **probs,
        "lambda_home": round(lambda_home, 3),
        "lambda_away": round(lambda_away, 3),
        "top_scorelines": top_scorelines(matrix),
    }
