"""
Fetch current FIFA world rankings.
Source: API-Football or manual CSV from https://www.fifa.com/fifa-world-ranking
Output: data/raw/fifa_rankings.csv  (columns: team, fifa_rank, fifa_points)
"""
import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
RAW_DIR = os.path.join(os.path.dirname(__file__), "../../data/raw")

def fetch_rankings_api():
    """Use API-Football to get national team rankings."""
    url = "https://v3.football.api-sports.io/teams/countries"
    headers = {"x-apisports-key": os.getenv("API_FOOTBALL_KEY")}
    r = requests.get(url, headers=headers)
    return r.json()

def load_manual_rankings(csv_path: str) -> pd.DataFrame:
    """
    Fallback: load a manually downloaded FIFA rankings CSV.
    Expected columns: Rank, Team (country name)
    Download from: https://www.fifa.com/fifa-world-ranking
    """
    df = pd.read_csv(csv_path)
    df.columns = ["fifa_rank", "team"]
    return df

def fetch_rankings():
    manual_path = os.path.join(RAW_DIR, "fifa_rankings_manual.csv")
    if os.path.exists(manual_path):
        df = load_manual_rankings(manual_path)
    else:
        print("⚠️  No manual rankings CSV found. Using placeholder data.")
        # Placeholder — top 10 teams by approximate 2026 rank
        df = pd.DataFrame({
            "fifa_rank": range(1, 33),
            "team": [
                "Argentina", "France", "England", "Belgium", "Brazil",
                "Portugal", "Netherlands", "Spain", "Italy", "Croatia",
                "Germany", "Morocco", "Japan", "USA", "Mexico",
                "Colombia", "Uruguay", "Denmark", "Switzerland", "Australia",
                "Senegal", "South Korea", "Poland", "Iran", "Canada",
                "Ecuador", "Ghana", "Serbia", "Cameroon", "Qatar",
                "Tunisia", "Saudi Arabia"
            ]
        })

    out = os.path.join(RAW_DIR, "fifa_rankings.csv")
    df.to_csv(out, index=False)
    print(f"✅ FIFA rankings saved ({len(df)} teams)")
    return df

if __name__ == "__main__":
    fetch_rankings()
