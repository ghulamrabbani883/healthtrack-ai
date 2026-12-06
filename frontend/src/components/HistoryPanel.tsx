
import { Clock3, ChevronDown, ChevronUp } from "lucide-react";
import { useState } from "react";

import type { PredictionHistoryItem } from "../types/health";

interface HistoryPanelProps {
  items: PredictionHistoryItem[];
  loading: boolean;
  error: string | null;
  onRefresh: () => void;
}

function formatSymptom(symptom: string): string {
  return symptom
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

export default function HistoryPanel({
  items,
  loading,
  error,
  onRefresh,
}: HistoryPanelProps) {
  const [expandedId, setExpandedId] = useState<number | null>(null);

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-slate-100 p-3 text-slate-700">
            <Clock3 size={20} />
          </div>

          <div>
            <h2 className="font-bold text-slate-900">Prediction history</h2>
            <p className="text-xs text-slate-500">
              Your saved predictions
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onRefresh}
          disabled={loading}
          className="text-sm font-semibold text-teal-700 hover:text-teal-900 disabled:opacity-50"
        >
          Refresh
        </button>
      </div>

      {loading && (
        <p className="py-6 text-center text-sm text-slate-500">
          Loading history...
        </p>
      )}

      {!loading && error && (
        <p className="rounded-xl bg-red-50 p-4 text-sm text-red-700">
          {error}
        </p>
      )}

      {!loading && !error && items.length === 0 && (
        <p className="rounded-xl border border-dashed border-slate-300 p-6 text-center text-sm text-slate-500">
          No predictions saved yet.
        </p>
      )}

      {!loading && !error && items.length > 0 && (
        <div className="space-y-3">
          {items.map((item) => {
            const expanded = expandedId === item.id;

            return (
              <div
                key={item.id}
                className="rounded-xl border border-slate-200"
              >
                <button
                  type="button"
                  onClick={() =>
                    setExpandedId(expanded ? null : item.id)
                  }
                  className="flex w-full items-center justify-between gap-3 p-4 text-left"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-slate-800">
                      {item.predictions[0]?.condition || "Prediction"}
                    </p>

                    <p className="mt-1 text-xs text-slate-400">
                      {new Date(item.created_at).toLocaleString()}
                    </p>
                  </div>

                  {expanded ? (
                    <ChevronUp size={18} className="shrink-0 text-slate-400" />
                  ) : (
                    <ChevronDown size={18} className="shrink-0 text-slate-400" />
                  )}
                </button>

                {expanded && (
                  <div className="space-y-3 border-t border-slate-100 p-4">
                    <div>
                      <p className="mb-2 text-xs font-semibold uppercase text-slate-400">
                        Symptoms
                      </p>

                      <div className="flex flex-wrap gap-2">
                        {item.symptoms.map((symptom) => (
                          <span
                            key={symptom}
                            className="rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-600"
                          >
                            {formatSymptom(symptom)}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div>
                      <p className="mb-2 text-xs font-semibold uppercase text-slate-400">
                        Predictions
                      </p>

                      {item.predictions.map((prediction) => (
                        <div
                          key={prediction.condition}
                          className="flex justify-between gap-3 py-1.5 text-sm"
                        >
                          <span className="text-slate-700">
                            {prediction.condition}
                          </span>

                          <span className="font-semibold tabular-nums text-teal-700">
                            {(prediction.score * 100).toFixed(1)}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
