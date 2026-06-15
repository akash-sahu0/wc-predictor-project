import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
RAW_DIR = os.path.join(os.path.dirname(__file__), "../../data/raw")

WC_2026_TEAMS = {
    # Europe
    "France": 2, "Spain": 9, "England": 10, "Germany": 25,
    "Portugal": 27, "Netherlands": 1118, "Belgium": 1, "Croatia": 3,
    "Italy": 768, "Switzerland": 15, "Denmark": 21, "Poland": 22,
    "Serbia": 14, "Austria": 44, "Turkey": 771, "Ukraine": 772,
    "Slovakia": 773, "Greece": 8,
    # South America
    "Brazil": 6, "Argentina": 26, "Colombia": 30, "Uruguay": 29,
    "Ecuador": 33, "Venezuela": 35, "Chile": 7, "Paraguay": 31,
    "Bolivia": 36, "Peru": 34,
    # North/Central America & Caribbean
    "USA": 16, "Mexico": 7, "Canada": 100, "Costa Rica": 81,
    "Panama": 82, "Honduras": 83, "Jamaica": 84,
    # Africa
    "Morocco": 32, "Senegal": 34, "Nigeria": 38, "Ghana": 35,
    "Cameroon": 37, "Algeria": 28, "Egypt": 23, "Ivory Coast": 39,
    "Mali": 40, "Tunisia": 36, "Congo DR": 41, "South Africa": 42,
    "Zambia": 44,
    # Asia
    "Japan": 21, "South Korea": 23, "Iran": 24, "Australia": 26,
    "Saudi Arabia": 25, "Qatar": 27, "Uzbekistan": 28, "Indonesia": 29,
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
            rows.append({
                "team_id": team_id,
                "team_name": team_name,
                "date": match["fixture"]["date"],
                "goals_scored": scored,
                "goals_conceded": conceded,
                "result": "W" if won else "L" if lost else "D"
            })
        print(f"  {team_name}: {len([r for r in rows if r['team_name'] == team_name])} matches")

    df = pd.DataFrame(rows)
    out = os.path.join(RAW_DIR, "recent_form.csv")
    df.to_csv(out, index=False)
    print(f"Saved {len(df)} matches across {len(team_map)} teams")
    return df

if __name__ == "__main__":
    fetch_form()
