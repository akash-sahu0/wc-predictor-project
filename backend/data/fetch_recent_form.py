import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
RAW_DIR = os.path.join(os.path.dirname(__file__), "../../data/raw")

WC_2026_TEAMS = {
    "Brazil": 6, "Argentina": 26, "France": 2, "Germany": 25,
    "Spain": 9, "England": 10, "Portugal": 27, "Netherlands": 1118,
    "Belgium": 1, "Croatia": 3, "Morocco": 32,
    "Japan": 21, "USA": 16, "Mexico": 7, "Uruguay": 29,
    "Colombia": 30, "Ecuador": 33, "Senegal": 34,
    "South Korea": 23, "Australia": 24, "Canada": 100,
    "Poland": 22, "Serbia": 14, "Switzerland": 15, "Denmark": 21,
}

def fetch_form(team_map=WC_2026_TEAMS):
    headers = {"x-apisports-key": os.getenv("API_FOOTBALL_KEY")}
    rows = []
    for team_name, team_id in team_map.items():
        url = f"https://v3.football.api-sports.io/fixtures?team={team_id}&season=2024"
        r = requests.get(url, headers=headers)
        data = r.json()
        for match in data.get("response", []):
            home = match["teams"]["home"]
            away = match["teams"]["away"]
            goals = match["goals"]
            if goals["home"] is None or goals["away"] is None:
                continue
            is_home = home["id"] == team_id
            scored = goals["home"] if is_home else goals["away"]
            conceded = goals["away"] if is_home else goals["home"]
            won = (is_home and home["winner"]) or (not is_home and away["winner"])
            lost = (is_home and away["winner"]) or (not is_home and home["winner"])
            rows.append({"team_id": team_id, "team_name": team_name, "date": match["fixture"]["date"], "goals_scored": scored, "goals_conceded": conceded, "result": "W" if won else "L" if lost else "D"})
    df = pd.DataFrame(rows)
    out = os.path.join(RAW_DIR, "recent_form.csv")
    df.to_csv(out, index=False)
    print(f"Saved form data: {len(df)} matches across {len(team_map)} teams")
    return df

if __name__ == "__main__":
    fetch_form()
