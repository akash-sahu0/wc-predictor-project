"""
Fetch match odds from The Odds API.
Markets: h2h (moneyline) — convert decimal odds to implied win probability.
Output: data/raw/odds.csv
Columns: home_team, away_team, commence_time, home_win_prob, draw_prob, away_win_prob
"""
import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
RAW_DIR = os.path.join(os.path.dirname(__file__), "../../data/raw")

ODDS_API_KEY = os.getenv("ODDS_API_KEY")
SPORT = "soccer_fifa_world_cup"

def decimal_to_prob(odds: float) -> float:
    """Convert decimal odds to raw implied probability (before vig removal)."""
    return 1 / odds if odds > 0 else 0

def remove_vig(home_raw: float, draw_raw: float, away_raw: float) -> tuple[float, float, float]:
    """Remove bookmaker margin (overround) to get true implied probabilities."""
    total = home_raw + draw_raw + away_raw
    return home_raw / total, draw_raw / total, away_raw / total

def fetch_odds():
    url = f"https://api.the-odds-api.com/v4/sports/{SPORT}/odds"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "us,uk",
        "markets": "h2h",
        "oddsFormat": "decimal"
    }
    r = requests.get(url, params=params)
    games = r.json()

    if isinstance(games, dict) and "message" in games:
        print(f"⚠️  API error: {games['message']}")
        return pd.DataFrame()

    rows = []
    for game in games:
        home_team = game["home_team"]
        away_team = game["away_team"]
        all_home, all_draw, all_away = [], [], []

        for bookmaker in game.get("bookmakers", []):
            for market in bookmaker["markets"]:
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

        avg_home = sum(all_home) / len(all_home)
        avg_draw = sum(all_draw) / len(all_draw) if all_draw else 3.5  # default draw odds
        avg_away = sum(all_away) / len(all_away)

        h_raw = decimal_to_prob(avg_home)
        d_raw = decimal_to_prob(avg_draw)
        a_raw = decimal_to_prob(avg_away)
        h_prob, d_prob, a_prob = remove_vig(h_raw, d_raw, a_raw)

        rows.append({
            "home_team": home_team,
            "away_team": away_team,
            "commence_time": game["commence_time"],
            "home_win_prob": round(h_prob, 4),
            "draw_prob": round(d_prob, 4),
            "away_win_prob": round(a_prob, 4),
            "avg_home_odds": round(avg_home, 3),
            "avg_draw_odds": round(avg_draw, 3),
            "avg_away_odds": round(avg_away, 3),
        })

    df = pd.DataFrame(rows)
    out = os.path.join(RAW_DIR, "odds.csv")
    df.to_csv(out, index=False)
    print(f"✅ Saved odds for {len(df)} matches")
    return df

if __name__ == "__main__":
    fetch_odds()
