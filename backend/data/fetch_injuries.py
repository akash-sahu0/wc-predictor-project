import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
RAW_DIR = os.path.join(os.path.dirname(__file__), "../../data/raw")

# Same team IDs from fetch_recent_form.py
WC_2026_TEAMS = {
    "Brazil": 6, "Argentina": 26, "France": 2, "Germany": 25,
    "Spain": 9, "England": 10, "Portugal": 27, "Netherlands": 1118,
    "Belgium": 1, "Croatia": 3, "Morocco": 32,
    "Japan": 21, "USA": 16, "Mexico": 7, "Uruguay": 29,
    "Colombia": 30, "Ecuador": 33, "Senegal": 34,
    "South Korea": 23, "Australia": 24, "Canada": 100,
    "Poland": 22, "Serbia": 14, "Switzerland": 15, "Denmark": 21,
}

# Key players per team — these are the ones that move the lambda if injured
KEY_PLAYERS = {
    "France": ["Kylian Mbappe"],
    "Argentina": ["Lionel Messi"],
    "Brazil": ["Vinicius Junior", "Rodrygo"],
    "England": ["Harry Kane", "Jude Bellingham"],
    "Portugal": ["Cristiano Ronaldo", "Bruno Fernandes"],
    "Germany": ["Florian Wirtz", "Jamal Musiala"],
    "Spain": ["Pedri", "Lamine Yamal"],
    "Netherlands": ["Virgil van Dijk"],
    "USA": ["Christian Pulisic"],
    "Morocco": ["Achraf Hakimi"],
}

# How much to reduce lambda if a key player is injured (per player)
KEY_PLAYER_LAMBDA_PENALTY = 0.12

def fetch_injuries(season=2026):
    headers = {"x-apisports-key": os.getenv("API_FOOTBALL_KEY")}
    rows = []

    for team_name, team_id in WC_2026_TEAMS.items():
        url = f"https://v3.football.api-sports.io/injuries?team={team_id}&season={season}"
        r = requests.get(url, headers=headers)
        data = r.json()

        for entry in data.get("response", []):
            player = entry.get("player", {})
            rows.append({
                "team_name": team_name,
                "team_id": team_id,
                "player_name": player.get("name"),
                "player_id": player.get("id"),
                "injury_type": entry.get("player", {}).get("reason"),
                "fixture_date": entry.get("fixture", {}).get("date"),
            })

    df = pd.DataFrame(rows)
    out = os.path.join(RAW_DIR, "injuries.csv")
    df.to_csv(out, index=False)
    print(f"✅ Saved {len(df)} injury records")
    return df

def get_lambda_adjustments(home_team: str, away_team: str) -> dict:
    """
    Returns lambda multipliers based on current injuries.
    Values < 1.0 = team is weakened.
    """
    injury_path = os.path.join(RAW_DIR, "injuries.csv")
    if not os.path.exists(injury_path):
        return {"home_multiplier": 1.0, "away_multiplier": 1.0, "notes": []}

    df = pd.read_csv(injury_path)
    notes = []
    home_mult = 1.0
    away_mult = 1.0

    for team, mult_key in [(home_team, "home"), (away_team, "away")]:
        key_players = KEY_PLAYERS.get(team, [])
        team_injuries = df[df["team_name"] == team]["player_name"].tolist()
        for player in key_players:
            if any(player.lower() in inj.lower() for inj in team_injuries if isinstance(inj, str)):
                penalty = KEY_PLAYER_LAMBDA_PENALTY
                if mult_key == "home":
                    home_mult -= penalty
                else:
                    away_mult -= penalty
                notes.append(f"⚠️ {player} ({team}) injured — lambda -{int(penalty*100)}%")

    return {
        "home_multiplier": max(0.5, home_mult),
        "away_multiplier": max(0.5, away_mult),
        "notes": notes
    }

if __name__ == "__main__":
    fetch_injuries()
