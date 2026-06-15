"""
Manually maintained injury/availability list.
Update this before each match day from:
- ESPN FC: https://www.espn.com/soccer/injuries
- BBC Sport: https://www.bbc.com/sport/football
- Transfermarkt: https://www.transfermarkt.com
"""

# Format: "Player Name": {"team": "Team", "status": "out"/"doubt", "reason": "..."}
CURRENT_INJURIES = {
    # Example entries — update before each match day
    "Kylian Mbappe":    {"team": "France",    "status": "doubt",  "reason": "Nose fracture"},
    "Virgil van Dijk":  {"team": "Netherlands","status": "out",   "reason": "Knee"},
    # Add more here as tournament progresses
}

# How much lambda drops per injured key player
PENALTIES = {
    "out":   0.15,   # Confirmed out
    "doubt": 0.07,   # 50/50 to play
}

KEY_PLAYERS = {
    "France":       ["Kylian Mbappe", "Antoine Griezmann"],
    "Argentina":    ["Lionel Messi", "Julian Alvarez"],
    "Brazil":       ["Vinicius Junior", "Rodrygo"],
    "England":      ["Harry Kane", "Jude Bellingham"],
    "Portugal":     ["Bruno Fernandes", "Cristiano Ronaldo"],
    "Germany":      ["Jamal Musiala", "Florian Wirtz"],
    "Spain":        ["Pedri", "Lamine Yamal"],
    "Netherlands":  ["Virgil van Dijk", "Cody Gakpo"],
    "USA":          ["Christian Pulisic", "Weston McKennie"],
    "Morocco":      ["Achraf Hakimi", "Hakim Ziyech"],
    "Japan":        ["Takefusa Kubo"],
    "Croatia":      ["Luka Modric"],
    "Belgium":      ["Kevin De Bruyne"],
    "Uruguay":      ["Darwin Nunez"],
    "Colombia":     ["Luis Diaz"],
    "Mexico":       ["Hirving Lozano"],
}

def get_lambda_adjustments(home_team: str, away_team: str) -> dict:
    notes = []
    home_mult = 1.0
    away_mult = 1.0

    for player, info in CURRENT_INJURIES.items():
        team = info["team"]
        status = info["status"]
        penalty = PENALTIES.get(status, 0)

        if team == home_team and player in KEY_PLAYERS.get(home_team, []):
            home_mult -= penalty
            notes.append(f"⚠️ {player} ({status}) — {home_team} attack -{int(penalty*100)}%")

        if team == away_team and player in KEY_PLAYERS.get(away_team, []):
            away_mult -= penalty
            notes.append(f"⚠️ {player} ({status}) — {away_team} attack -{int(penalty*100)}%")

    return {
        "home_multiplier": max(0.5, home_mult),
        "away_multiplier": max(0.5, away_mult),
        "notes": notes
    }
