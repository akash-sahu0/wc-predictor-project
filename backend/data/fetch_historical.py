"""
Fetch historical World Cup match results.
Source: Kaggle FIFA World Cup dataset (free).
Download: https://www.kaggle.com/datasets/abecklas/fifa-world-cup
Place WorldCupMatches.csv in data/raw/ before running.
Output: data/raw/historical_clean.csv
"""
import pandas as pd
import os

RAW_DIR = os.path.join(os.path.dirname(__file__), "../../data/raw")
os.makedirs(RAW_DIR, exist_ok=True)

def fetch_historical():
    path = os.path.join(RAW_DIR, "WorldCupMatches.csv")
    if not os.path.exists(path):
        print("⚠️  Place WorldCupMatches.csv in data/raw/ (download from Kaggle)")
        return None

    df = pd.read_csv(path)
    df = df[["Year", "Stage", "Home Team Name", "Away Team Name",
             "Home Team Goals", "Away Team Goals"]].dropna()
    df.columns = ["year", "stage", "home_team", "away_team", "home_goals", "away_goals"]
    df["home_goals"] = df["home_goals"].astype(int)
    df["away_goals"] = df["away_goals"].astype(int)
    out = os.path.join(RAW_DIR, "historical_clean.csv")
    df.to_csv(out, index=False)
    print(f"✅ Saved {len(df)} historical matches to {out}")
    return df

if __name__ == "__main__":
    fetch_historical()
