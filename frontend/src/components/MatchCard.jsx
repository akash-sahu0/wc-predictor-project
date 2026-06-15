/**
 * Match card — shows team names, W/D/L probability bar, upset alert,
 * expected goals, and top predicted scorelines.
 *
 * Props:
 *   homeTeam, awayTeam     (string)
 *   homeRank, awayRank     (int — FIFA rank)
 *   homeProb, drawProb, awayProb  (float 0-1)
 *   upsetAlert             (bool)
 *   upsetMagnitude         (float)
 *   lambdaHome, lambdaAway (float — expected goals)
 *   topScoringlines        (array of {home_goals, away_goals, prob})
 *   stage                  (string)
 *   loading                (bool)
 */
import ProbabilityBar from "./ProbabilityBar";

const FLAG_MAP = {
  "USA": "🇺🇸", "Mexico": "🇲🇽", "Brazil": "🇧🇷", "Argentina": "🇦🇷",
  "France": "🇫🇷", "England": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "Germany": "🇩🇪", "Spain": "🇪🇸",
  "Portugal": "🇵🇹", "Morocco": "🇲🇦", "Japan": "🇯🇵", "Italy": "🇮🇹",
  "Netherlands": "🇳🇱", "Belgium": "🇧🇪", "Croatia": "🇭🇷", "Poland": "🇵🇱",
  "South Korea": "🇰🇷", "Australia": "🇦🇺", "Canada": "🇨🇦", "Ecuador": "🇪🇨",
  "Senegal": "🇸🇳", "Ghana": "🇬🇭", "Iran": "🇮🇷", "Serbia": "🇷🇸",
  "Switzerland": "🇨🇭", "Denmark": "🇩🇰", "Uruguay": "🇺🇾", "Colombia": "🇨🇴",
};

function TeamBlock({ team, rank, isHome }) {
  const flag = FLAG_MAP[team] || "🏴";
  return (
    <div className={`flex flex-col items-center gap-1 ${isHome ? "text-left" : "text-right"}`}>
      <span className="text-2xl">{flag}</span>
      <span className="text-white font-bold text-base leading-tight">{team}</span>
      <span className="text-gray-500 text-xs">#{rank}</span>
    </div>
  );
}

export default function MatchCard({
  homeTeam, awayTeam, homeRank, awayRank,
  homeProb, drawProb, awayProb,
  upsetAlert, upsetMagnitude,
  lambdaHome, lambdaAway,
  topScoringlines,
  stage, loading
}) {
  return (
    <div className={`
      bg-gray-800/80 backdrop-blur rounded-2xl p-5 shadow-lg
      border transition-all duration-200
      ${upsetAlert
        ? "border-orange-500/60 shadow-orange-900/20"
        : "border-gray-700/60 hover:border-emerald-500/40"
      }
    `}>
      {/* Stage + upset badge */}
      <div className="flex items-center justify-between mb-4">
        <span className="text-xs text-gray-500 font-medium uppercase tracking-wide">{stage}</span>
        {upsetAlert && (
          <span className="text-xs bg-orange-500/20 border border-orange-500/40 text-orange-300 px-2.5 py-0.5 rounded-full font-medium">
            🔥 Upset Alert · +{((upsetMagnitude || 0) * 100).toFixed(0)}%
          </span>
        )}
      </div>

      {/* Teams */}
      <div className="flex items-center justify-between mb-5">
        <TeamBlock team={homeTeam} rank={homeRank} isHome />
        <span className="text-gray-600 font-bold text-lg">vs</span>
        <TeamBlock team={awayTeam} rank={awayRank} />
      </div>

      {/* Probability bar */}
      {loading ? (
        <div className="space-y-2">
          <div className="h-4 bg-gray-700 rounded animate-pulse" />
          <div className="h-2.5 bg-gray-700 rounded-full animate-pulse" />
        </div>
      ) : (
        <ProbabilityBar
          homeProb={homeProb}
          drawProb={drawProb}
          awayProb={awayProb}
          homeTeam={homeTeam}
          awayTeam={awayTeam}
        />
      )}

      {/* Expected goals + top scoreline */}
      {!loading && lambdaHome && (
        <div className="mt-4 pt-4 border-t border-gray-700/50 flex justify-between text-xs text-gray-500">
          <span>xG: <span className="text-emerald-400">{lambdaHome?.toFixed(2)}</span> — <span className="text-red-400">{lambdaAway?.toFixed(2)}</span></span>
          {topScoringlines?.[0] && (
            <span>
              Most likely: <span className="text-gray-300">
                {topScoringlines[0].home_goals}–{topScoringlines[0].away_goals}
              </span>{" "}
              ({((topScoringlines[0].prob || 0) * 100).toFixed(1)}%)
            </span>
          )}
        </div>
      )}
    </div>
  );
}
