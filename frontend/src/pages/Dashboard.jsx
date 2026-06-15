/**
 * Main dashboard — fetches all fixtures from the backend and renders match cards.
 * Falls back to demo data if the backend isn't running yet.
 */
import { useState, useEffect } from "react";
import MatchCard from "../components/MatchCard";
import FilterBar from "../components/FilterBar";
import { getFixtures } from "../lib/api";

// Demo fixtures shown when backend isn't running
const DEMO_FIXTURES = [
  {
    home_team: "USA",       away_team: "Mexico",    home_rank: 14, away_rank: 15,
    stage: "Group Stage",   group: "A",
    home_win: 0.38, draw: 0.27, away_win: 0.35,
    upset_alert: false, upset_magnitude: 0.03,
    lambda_home: 1.21, lambda_away: 1.18,
    top_scorelines: [{ home_goals: 1, away_goals: 1, prob: 0.121 }]
  },
  {
    home_team: "Brazil",    away_team: "Argentina", home_rank: 5,  away_rank: 1,
    stage: "Group Stage",   group: "B",
    home_win: 0.41, draw: 0.26, away_win: 0.33,
    upset_alert: false, upset_magnitude: 0.05,
    lambda_home: 1.45, lambda_away: 1.28,
    top_scorelines: [{ home_goals: 1, away_goals: 1, prob: 0.118 }]
  },
  {
    home_team: "Japan",     away_team: "Germany",   home_rank: 20, away_rank: 15,
    stage: "Group Stage",   group: "D",
    home_win: 0.37, draw: 0.28, away_win: 0.35,
    upset_alert: true, upset_magnitude: 0.19,
    lambda_home: 1.15, lambda_away: 1.09,
    top_scorelines: [{ home_goals: 1, away_goals: 0, prob: 0.131 }]
  },
  {
    home_team: "France",    away_team: "England",   home_rank: 2,  away_rank: 4,
    stage: "Group Stage",   group: "C",
    home_win: 0.44, draw: 0.25, away_win: 0.31,
    upset_alert: false, upset_magnitude: 0.02,
    lambda_home: 1.52, lambda_away: 1.31,
    top_scorelines: [{ home_goals: 1, away_goals: 1, prob: 0.120 }]
  },
  {
    home_team: "Morocco",   away_team: "Portugal",  home_rank: 12, away_rank: 6,
    stage: "Round of 16",
    home_win: 0.32, draw: 0.27, away_win: 0.41,
    upset_alert: true, upset_magnitude: 0.22,
    lambda_home: 1.08, lambda_away: 1.39,
    top_scorelines: [{ home_goals: 1, away_goals: 1, prob: 0.119 }]
  },
  {
    home_team: "Argentina", away_team: "France",    home_rank: 1,  away_rank: 2,
    stage: "Final",
    home_win: 0.43, draw: 0.26, away_win: 0.31,
    upset_alert: false, upset_magnitude: 0.04,
    lambda_home: 1.48, lambda_away: 1.29,
    top_scorelines: [{ home_goals: 1, away_goals: 1, prob: 0.122 }]
  },
];

export default function Dashboard() {
  const [stage, setStage] = useState("All");
  const [fixtures, setFixtures] = useState([]);
  const [loading, setLoading] = useState(true);
  const [usingDemo, setUsingDemo] = useState(false);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const data = await getFixtures();
        setFixtures(data.fixtures || DEMO_FIXTURES);
      } catch {
        setFixtures(DEMO_FIXTURES);
        setUsingDemo(true);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const filtered = stage === "All"
    ? fixtures
    : fixtures.filter((f) => f.stage === stage);

  const upsetCount = fixtures.filter((f) => f.upset_alert).length;

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      <div className="max-w-3xl mx-auto px-4 py-8">

        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-1">
            <h1 className="text-3xl font-bold text-white">⚽ WC Predictor</h1>
            {usingDemo && (
              <span className="text-xs bg-yellow-500/20 border border-yellow-500/30 text-yellow-300 px-2 py-0.5 rounded-full">
                Demo Mode
              </span>
            )}
          </div>
          <p className="text-gray-400 text-sm">
            Poisson regression · Win/Draw/Loss probabilities · Upset detection
          </p>
          {upsetCount > 0 && !loading && (
            <p className="text-orange-400 text-sm mt-2">
              🔥 {upsetCount} upset {upsetCount === 1 ? "alert" : "alerts"} detected
            </p>
          )}
        </div>

        {/* Filter */}
        <FilterBar active={stage} onChange={setStage} />

        {/* Match cards */}
        <div className="space-y-4">
          {loading
            ? Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="bg-gray-800 rounded-2xl p-5 h-40 animate-pulse" />
              ))
            : filtered.map((f) => (
                <MatchCard
                  key={`${f.home_team}-${f.away_team}`}
                  homeTeam={f.home_team}
                  awayTeam={f.away_team}
                  homeRank={f.home_rank}
                  awayRank={f.away_rank}
                  homeProb={f.home_win}
                  drawProb={f.draw}
                  awayProb={f.away_win}
                  upsetAlert={f.upset_alert}
                  upsetMagnitude={f.upset_magnitude}
                  lambdaHome={f.lambda_home}
                  lambdaAway={f.lambda_away}
                  topScoringlines={f.top_scorelines}
                  stage={f.stage}
                  loading={false}
                />
              ))
          }
        </div>

        {filtered.length === 0 && !loading && (
          <div className="text-center text-gray-500 py-16">
            No {stage} fixtures yet.
          </div>
        )}

        {/* Footer */}
        <p className="text-center text-gray-600 text-xs mt-10">
          Model: Poisson regression · Data: FIFA rankings + historical WC results
        </p>
      </div>
    </div>
  );
}
