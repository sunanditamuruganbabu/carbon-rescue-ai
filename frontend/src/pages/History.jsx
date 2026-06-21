import { useEffect } from "react";
import { Link } from "react-router-dom";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
} from "chart.js";
import { Line } from "react-chartjs-2";
import { api } from "../api/client";
import { useAsyncAction } from "../hooks/useAsyncAction";
import { ErrorState, LoadingState, EmptyState } from "../components/StateViews";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip);

export default function History() {
  const list = useAsyncAction();

  useEffect(() => {
    list.run(() => api.listEntries());
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function handleDelete(id) {
    // Reuses the same loading/error state as the initial list fetch,
    // so a failed delete surfaces through the same ErrorState UI
    // instead of needing separate state to track.
    list.run(async () => {
      await api.deleteEntry(id);
      return api.listEntries();
    });
  }

  const entries = list.data ? [...list.data].reverse() : [];

  const chartData = {
    labels: entries.map((e) => new Date(e.created_at).toLocaleDateString()),
    datasets: [
      {
        label: "kg CO₂e / year",
        data: entries.map((e) => e.total_kg_co2_year),
        borderColor: "#3D5C42",
        backgroundColor: "#3D5C42",
        tension: 0.2,
      },
    ],
  };

  return (
    <div>
      <h1 className="font-display text-3xl">History</h1>
      <p className="mt-2 text-sage">Your saved calculations over time.</p>

      {list.status === "loading" && (
        <div className="mt-8">
          <LoadingState label="Loading history" />
        </div>
      )}

      {list.status === "error" && (
        <div className="mt-8">
          <ErrorState message={list.error} onRetry={() => list.run(() => api.listEntries())} />
        </div>
      )}

      {list.status === "success" && entries.length === 0 && (
        <div className="mt-8">
          <EmptyState
            title="No entries yet"
            description="Save a calculation to start tracking your progress here."
            action={
              <Link
                to="/"
                className="mt-2 rounded-sm bg-moss px-4 py-2 text-sm text-paper hover:bg-moss/90"
              >
                Go to calculator
              </Link>
            }
          />
        </div>
      )}

      {entries.length > 0 && (
        <>
          <div className="mt-8 rounded-md border border-sage/30 p-5">
            <Line
              data={chartData}
              aria-label="Line chart of your carbon footprint over time"
              options={{
                responsive: true,
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true } },
              }}
            />
            {/*
              Chart.js renders to a <canvas>, which screen readers can't
              meaningfully describe beyond the aria-label above. This
              table carries the same data as actual accessible markup so
              screen reader users get the real values, not just "there's
              a chart here."
            */}
            <table className="sr-only">
              <caption>Your carbon footprint over time, in kg CO₂e per year</caption>
              <thead>
                <tr>
                  <th scope="col">Date</th>
                  <th scope="col">kg CO₂e / year</th>
                </tr>
              </thead>
              <tbody>
                {entries.map((entry) => (
                  <tr key={entry.id}>
                    <td>{new Date(entry.created_at).toLocaleDateString()}</td>
                    <td>{Math.round(entry.total_kg_co2_year).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <ul className="mt-8 flex flex-col divide-y divide-sage/20">
            {entries.map((entry) => (
              <li key={entry.id} className="flex items-center justify-between gap-4 py-3">
                <div>
                  <p className="tabular text-lg">
                    {Math.round(entry.total_kg_co2_year).toLocaleString()} kg
                  </p>
                  <p className="text-sm text-sage">
                    {new Date(entry.created_at).toLocaleString()} · {entry.diet_type}
                  </p>
                </div>
                <button
                  onClick={() => handleDelete(entry.id)}
                  className="rounded-sm border border-ink/15 px-3 py-1.5 text-sm text-ink/70 hover:bg-ink/5"
                  aria-label={`Delete entry from ${new Date(entry.created_at).toLocaleDateString()}`}
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
