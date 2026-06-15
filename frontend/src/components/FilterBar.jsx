/**
 * Stage filter tabs for switching between tournament rounds.
 */
const STAGES = [
  "All",
  "Group Stage",
  "Round of 16",
  "Quarterfinals",
  "Semifinals",
  "Final",
];

export default function FilterBar({ active, onChange }) {
  return (
    <div className="flex gap-2 flex-wrap mb-6">
      {STAGES.map((stage) => (
        <button
          key={stage}
          onClick={() => onChange(stage)}
          className={`
            px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-150
            ${active === stage
              ? "bg-emerald-500 text-white shadow-lg shadow-emerald-900/30"
              : "bg-gray-800 text-gray-400 hover:bg-gray-700 hover:text-gray-200"
            }
          `}
        >
          {stage}
        </button>
      ))}
    </div>
  );
}
