/**
 * The signature visual of the app: a single horizontal bar segmented
 * by emission category, proportional to each category's share of the
 * total. Reused across Calculator, Simulator (before/after), and
 * History so the visual language stays consistent everywhere a
 * footprint is shown.
 */

const CATEGORIES = [
  { key: "electricity_kg", label: "Electricity", color: "#3D5C42" },
  { key: "transport_kg", label: "Transport", color: "#7A8B7F" },
  { key: "flights_kg", label: "Flights", color: "#C4622D" },
  { key: "diet_kg", label: "Diet", color: "#A68A5B" },
];

export default function FootprintBar({ breakdown, total, compact = false }) {
  if (!breakdown || !total) return null;

  return (
    <div role="img" aria-label={`Footprint breakdown: ${CATEGORIES.map(
      (c) => `${c.label} ${Math.round((breakdown[c.key] / total) * 100)}%`
    ).join(", ")}`}>
      <div className={`flex w-full overflow-hidden rounded-sm ${compact ? "h-2" : "h-4"}`}>
        {CATEGORIES.map((cat) => {
          const pct = total > 0 ? (breakdown[cat.key] / total) * 100 : 0;
          if (pct <= 0) return null;
          return (
            <div
              key={cat.key}
              style={{ width: `${pct}%`, backgroundColor: cat.color }}
              className="h-full first:rounded-l-sm last:rounded-r-sm"
            />
          );
        })}
      </div>
      {!compact && (
        <div className="mt-3 flex flex-wrap gap-x-5 gap-y-1.5">
          {CATEGORIES.map((cat) => (
            <div key={cat.key} className="flex items-center gap-1.5 text-sm text-sage">
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: cat.color }}
                aria-hidden="true"
              />
              <span>{cat.label}</span>
              <span className="tabular text-ink/70">
                {Math.round(breakdown[cat.key]).toLocaleString()} kg
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
