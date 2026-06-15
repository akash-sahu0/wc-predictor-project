# World Cup Predictor

A full-stack soccer match prediction system using Poisson regression and multi-source data.

## Stack
- **Backend**: Python (FastAPI, scikit-learn, pandas)
- **Frontend**: React + Tailwind CSS

## Project Structure

```
wc-predictor/
├── backend/
│   ├── data/
│   │   ├── fetch_historical.py       # Pull historical WC match results
│   │   ├── fetch_fifa_rankings.py    # Scrape FIFA world rankings
│   │   ├── fetch_recent_form.py      # API-Football: last 10 matches per team
│   │   ├── fetch_player_stats.py     # FBref via soccerdata lib
│   │   ├── fetch_odds.py             # The Odds API (soccer WC markets)
│   │   └── merge_features.py         # Combine all sources into feature matrix
│   ├── models/
│   │   ├── poisson_model.py          # Core Poisson regression model
│   │   ├── train.py                  # Train on historical data
│   │   ├── predict.py                # Generate W/D/L % for any matchup
│   │   └── upset_score.py            # Upset likelihood calculator
│   └── api/
│       └── main.py                   # FastAPI server exposing predictions
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── MatchCard.jsx          # W/D/L % bars + upset flag
│       │   ├── ProbabilityBar.jsx     # Animated horizontal bar
│       │   └── FilterBar.jsx         # Group/knockout round filter
│       ├── pages/
│       │   └── Dashboard.jsx         # Main dashboard layout
│       └── lib/
│           └── api.js                # Fetch wrapper for backend calls
├── requirements.txt
└── .env.example
```

## Setup
1. `pip install -r requirements.txt`
2. Copy `.env.example` → `.env` and fill in API keys
3. `python backend/data/fetch_historical.py` → pull data
4. `python backend/models/train.py` → train model
5. `uvicorn backend.api.main:app --reload` → start API
6. `cd frontend && npm install && npm run dev` → start dashboard
