"""
Upset score calculator.

Compares the model's predicted win probabilities against what FIFA rankings
alone would imply. A high upset score means the model sees the underdog
as more competitive than their ranking suggests.

Upset alert threshold: model disagrees with rankings by >15 percentage points.
"""

UPSET_THRESHOLD = 0.15  # Flag as upset alert if delta exceeds this


def ranking_implied_prob(home_rank: int, away_rank: int) -> dict:
    """
    Derive naive win probabilities purely from FIFA ranking gap.
    Uses a logistic (Elo-style) formula:
      P(home wins) = 1 / (1 + 10^(-rank_diff / 200))
    
    rank_diff = away_rank - home_rank
      positive → home is better ranked → higher home win probability
      negative → away is better ranked → lower home win probability

    Draw probability is approximated as 25% of the probability space
    (standard rough estimate for international soccer).
    """
    rank_diff = away_rank - home_rank
    raw_home = 1 / (1 + 10 ** (-rank_diff / 200))
    raw_away = 1 - raw_home

    # Reserve ~25% for draws, proportionally reduce win probs
    draw_weight = 0.25
    home_prob = raw_home * (1 - draw_weight)
    away_prob = raw_away * (1 - draw_weight)

    return {
        "home_win_implied": round(home_prob, 4),
        "draw_implied":     round(draw_weight, 4),
        "away_win_implied": round(away_prob, 4),
    }


def upset_score(model_probs: dict, home_rank: int, away_rank: int) -> dict:
    """
    Compute upset scores by comparing model vs ranking-implied probabilities.

    Positive home_upset_score → model likes home team MORE than rankings suggest.
    Positive away_upset_score → model likes away team MORE than rankings suggest.
    upset_alert = True if either team's score exceeds UPSET_THRESHOLD.

    Args:
        model_probs: dict with keys home_win, draw, away_win (from predict.py)
        home_rank:   FIFA ranking of home team (lower = stronger)
        away_rank:   FIFA ranking of away team
    """
    implied = ranking_implied_prob(home_rank, away_rank)

    home_delta = model_probs["home_win"] - implied["home_win_implied"]
    away_delta = model_probs["away_win"] - implied["away_win_implied"]

    # Which team is the underdog?
    home_is_underdog = home_rank > away_rank
    away_is_underdog = away_rank > home_rank

    # Upset = underdog is outperforming their implied probability
    home_upset = home_delta if home_is_underdog else 0.0
    away_upset = away_delta if away_is_underdog else 0.0
    max_upset = max(abs(home_upset), abs(away_upset))

    return {
        "home_upset_score": round(home_upset, 4),
        "away_upset_score": round(away_upset, 4),
        "upset_magnitude":  round(max_upset, 4),
        "upset_alert":      max_upset >= UPSET_THRESHOLD,
        "implied_probs":    implied,
    }
