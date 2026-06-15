"""
Merge all data sources into a single feature matrix for training.
Output: data/processed/features.csv

Each row = one historical match with features:
- home_team, away_team
- home_goals, away_goals (targets for Poisson model)
- home_rank, away_rank (FIFA rankings)
- rank_delta (away_rank - home_rank; positive = home is stronger)
- home_avg_scored, home_avg_conceded (last 10 match form)
- away_avg_scored, away_avg_conceded
- home_win_rate, away_win_rate
- result (H/D/A)
"""
import pandas as pd
import os

RAW = os.path.join(os.path.dirname(__file__), "../../data/raw")
PROCESSED = os.path.join(os.path.dirname(__file__), "../../data/processed")
os.makedirs(PROCESSED, exist_ok=True)

def build_features():
    # Load core data
    matches = pd.read_csv(f"{RAW}/historical_clean.csv")
    rankings = pd.read_csv(f"{RAW}/fifa_rankings.csv")   # team, fifa_rank

    # Try to load form data (optional)
    form_path = f"{RAW}/recent_form.csv"
    has_form = os.path.exists(form_path)
    if has_form:
        form = pd.read_csv(form_path)
        form_agg = form.groupby("team_name").agg(
            avg_scored=("goals_scored", "mean"),
            avg_conceded=("goals_conceded", "mean"),
            win_rate=("result", lambda x: (x == "W").mean())
        ).reset_index().rename(columns={"team_name": "team"})

    # Merge FIFA rankings onto home team
    df = matches.merge(
        rankings.rename(columns={"team": "home_team", "fifa_rank": "home_rank"}),
        on="home_team", how="left"
    )
    # Merge FIFA rankings onto away team
    df = df.merge(
        rankings.rename(columns={"team": "away_team", "fifa_rank": "away_rank"}),
        on="away_team", how="left"
    )

    # Fill missing ranks with median (teams not in current rankings list)
    median_rank = rankings["fifa_rank"].median()
    df["home_rank"] = df["home_rank"].fillna(median_rank)
    df["away_rank"] = df["away_rank"].fillna(median_rank)

    # Rank delta: positive = home is higher ranked (lower rank number = better)
    df["rank_delta"] = df["away_rank"] - df["home_rank"]

    # Merge form if available
    if has_form:
        df = df.merge(
            form_agg.rename(columns={
                "team": "home_team",
                "avg_scored": "home_avg_scored",
                "avg_conceded": "home_avg_conceded",
                "win_rate": "home_win_rate"
            }),
            on="home_team", how="left"
        )
        df = df.merge(
            form_agg.rename(columns={
                "team": "away_team",
                "avg_scored": "away_avg_scored",
                "avg_conceded": "away_avg_conceded",
                "win_rate": "away_win_rate"
            }),
            on="away_team", how="left"
        )
        # Fill NaN form stats with global averages
        for col in ["home_avg_scored", "home_avg_conceded", "away_avg_scored", "away_avg_conceded"]:
            df[col] = df[col].fillna(df[col].mean())
        for col in ["home_win_rate", "away_win_rate"]:
            df[col] = df[col].fillna(0.33)
    else:
        print("⚠️  No form data found — skipping form features")

    # Result label
    df["result"] = df.apply(
        lambda r: "H" if r["home_goals"] > r["away_goals"]
                  else "A" if r["away_goals"] > r["home_goals"]
                  else "D", axis=1
    )

    out = f"{PROCESSED}/features.csv"
    df.to_csv(out, index=False)
    print(f"✅ Feature matrix saved: {df.shape[0]} matches, {df.shape[1]} columns → {out}")
    return df

if __name__ == "__main__":
    build_features()
