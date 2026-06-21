import { useState } from "react";
import { api } from "../api/client";
import { useAsyncAction } from "../hooks/useAsyncAction";
import FootprintForm, { DEFAULT_FOOTPRINT_INPUT } from "../components/FootprintForm";
import FootprintBar from "../components/FootprintBar";
import { ErrorState, LoadingState } from "../components/StateViews";

export default function Simulator() {
  const [baseline, setBaseline] = useState(DEFAULT_FOOTPRINT_INPUT);
  const [adjusted, setAdjusted] = useState(DEFAULT_FOOTPRINT_INPUT);
  const sim = useAsyncAction();

  function handleCompare() {
    sim.run(() => api.simulate(baseline, adjusted));
  }

  const improved = sim.data && sim.data.delta_kg_co2_year < 0;

  return (
    <div>
      <h1 className="font-display text-3xl">What if you changed something?</h1>
      <p className="mt-2 max-w-2xl text-sage">
        Set your current habits as the baseline, then adjust the second set
        of inputs to see the projected change in your footprint.
      </p>

      <div className="mt-10 grid gap-10 md:grid-cols-2">
        <div>
          <h2 className="font-display text-xl">Baseline</h2>
          <div className="mt-5">
            <FootprintForm values={baseline} onChange={setBaseline} idPrefix="base" />
          </div>
        </div>
        <div>
          <h2 className="font-display text-xl">Adjusted scenario</h2>
          <div className="mt-5">
            <FootprintForm values={adjusted} onChange={setAdjusted} idPrefix="adj" />
          </div>
        </div>
      </div>

      <button
        onClick={handleCompare}
        disabled={sim.status === "loading"}
        className="mt-8 rounded-sm bg-moss px-5 py-2.5 text-paper transition-colors hover:bg-moss/90 disabled:opacity-50"
      >
        {sim.status === "loading" ? "Comparing…" : "Compare scenarios"}
      </button>

      {sim.status === "error" && (
        <div className="mt-6">
          <ErrorState message={sim.error} onRetry={handleCompare} />
        </div>
      )}

      {sim.status === "loading" && <div className="mt-6"><LoadingState label="Comparing" /></div>}

      {sim.data && (
        <section className="mt-10 border-t border-ink/10 pt-8" aria-live="polite">
          <p
            className={`font-display text-4xl ${improved ? "text-moss" : "text-clay"}`}
          >
            {improved ? "−" : "+"}
            {Math.abs(Math.round(sim.data.delta_kg_co2_year)).toLocaleString()}
            <span className="ml-2 text-lg font-body text-sage">
              kg CO₂e / year ({Math.abs(sim.data.delta_pct)}%{" "}
              {improved ? "lower" : "higher"})
            </span>
          </p>

          <div className="mt-8 grid gap-8 md:grid-cols-2">
            <div>
              <p className="text-sm font-medium text-sage">Baseline</p>
              <p className="tabular mt-1 text-2xl">
                {Math.round(sim.data.baseline.total_kg_co2_year).toLocaleString()} kg
              </p>
              <div className="mt-3">
                <FootprintBar
                  breakdown={sim.data.baseline.breakdown}
                  total={sim.data.baseline.total_kg_co2_year}
                  compact
                />
              </div>
            </div>
            <div>
              <p className="text-sm font-medium text-sage">Adjusted</p>
              <p className="tabular mt-1 text-2xl">
                {Math.round(sim.data.adjusted.total_kg_co2_year).toLocaleString()} kg
              </p>
              <div className="mt-3">
                <FootprintBar
                  breakdown={sim.data.adjusted.breakdown}
                  total={sim.data.adjusted.total_kg_co2_year}
                  compact
                />
              </div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
