import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { useAsyncAction } from "../hooks/useAsyncAction";
import FootprintForm, { DEFAULT_FOOTPRINT_INPUT } from "../components/FootprintForm";
import FootprintBar from "../components/FootprintBar";
import { ErrorState, LoadingState } from "../components/StateViews";

export default function Calculator() {
  const [inputs, setInputs] = useState(DEFAULT_FOOTPRINT_INPUT);
  const preview = useAsyncAction();
  const save = useAsyncAction();
  const navigate = useNavigate();

  // Live preview: recalculate (without saving) whenever inputs change.
  useEffect(() => {
    const timeout = setTimeout(() => {
      preview.run(() => api.calculate(inputs));
    }, 300);
    return () => clearTimeout(timeout);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [inputs]);

  async function handleSave() {
    const saved = await save.run(() => api.saveEntry(inputs));
    if (saved) navigate("/history");
  }

  return (
    <div className="grid gap-10 md:grid-cols-2">
      <section aria-labelledby="calc-heading">
        <h1 id="calc-heading" className="font-display text-3xl">
          Calculate your footprint
        </h1>
        <p className="mt-2 text-sage">
          Enter your typical monthly habits. Results update as you type.
        </p>
        <div className="mt-8">
          <FootprintForm values={inputs} onChange={setInputs} idPrefix="calc" />
        </div>
      </section>

      <section aria-labelledby="result-heading" aria-live="polite">
        <h2 id="result-heading" className="font-display text-3xl">
          Your estimate
        </h2>

        {preview.status === "loading" && !preview.data && <LoadingState label="Calculating" />}

        {preview.status === "error" && (
          <div className="mt-4">
            <ErrorState
              message={preview.error}
              onRetry={() => preview.run(() => api.calculate(inputs))}
            />
          </div>
        )}

        {preview.data && (
          <div className="mt-6">
            <p className="tabular font-display text-5xl">
              {Math.round(preview.data.total_kg_co2_year).toLocaleString()}
              <span className="ml-2 text-lg font-body text-sage">kg CO₂e / year</span>
            </p>
            <p className="mt-2 text-sage">
              That's{" "}
              <span className="tabular text-ink">
                {preview.data.comparison_to_global_average_pct}%
              </span>{" "}
              of the global average annual footprint.
            </p>

            <div className="mt-8">
              <FootprintBar
                breakdown={preview.data.breakdown}
                total={preview.data.total_kg_co2_year}
              />
            </div>

            <button
              onClick={handleSave}
              disabled={save.status === "loading"}
              className="mt-8 rounded-sm bg-moss px-5 py-2.5 text-paper transition-colors hover:bg-moss/90 disabled:opacity-50"
            >
              {save.status === "loading" ? "Saving…" : "Save to history"}
            </button>

            {save.status === "error" && (
              <div className="mt-4">
                <ErrorState message={save.error} onRetry={handleSave} />
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
