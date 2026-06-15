/**
 * Animated tricolor bar showing home / draw / away win probabilities.
 * Props:
 *   homeProb  (float 0-1)
 *   drawProb  (float 0-1)
 *   awayProb  (float 0-1)
 *   homeTeam  (string)
 *   awayTeam  (string)
 */
export default function ProbabilityBar({ homeProb, drawProb, awayProb, homeTeam, awayTeam }) {
  const pct = (v) => `${((v || 0) * 100).toFixed(1)}%`;
  const barPct = (v) => `${((v || 0) * 100).toFixed(2)}%`;

  return (
    <div className="w-full space-y-2">
      {/* Percentage labels */}
      <div className="flex justify-between text-sm font-semibold">
        <span className="text-emerald-400">{pct(homeProb)}</span>
        <span className="text-gray-400 text-xs pt-0.5">Draw {pct(drawProb)}</span>
        <span className="text-red-400">{pct(awayProb)}</span>
      </div>

      {/* Tricolor bar */}
      <div className="flex h-2.5 rounded-full overflow-hidden bg-gray-700">
        <div
          className="bg-emerald-500 transition-all duration-700 ease-out"
          style={{ width: barPct(homeProb) }}
        />
        <div
          className="bg-gray-500 transition-all duration-700 ease-out"
          style={{ width: barPct(drawProb) }}
        />
        <div
          className="bg-red-500 transition-all duration-700 ease-out"
          style={{ width: barPct(awayProb) }}
        />
      </div>

      {/* Team labels below bar */}
      <div className="flex justify-between text-xs text-gray-500">
        <span>{homeTeam} win</span>
        <span>{awayTeam} win</span>
      </div>
    </div>
  );
}
