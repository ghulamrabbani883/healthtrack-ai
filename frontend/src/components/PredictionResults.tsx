
import { Activity, CheckCircle2, Download } from "lucide-react";

import type { PredictionResponse } from "../types/health";

interface PredictionResultsProps {
  result: PredictionResponse;
}

function formatSymptom(symptom: string): string {
  return symptom
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

export default function PredictionResults({
  result,
}: PredictionResultsProps) {
  const downloadUrl = `data:application/json;charset=utf-8,${encodeURIComponent(
    JSON.stringify(result, null, 2)
  )}`;

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-teal-50 p-3 text-teal-700">
            <CheckCircle2 size={22} />
          </div>

          <div>
            <h2 className="text-xl font-bold text-slate-900">
              Prediction results
            </h2>
            <p className="text-sm text-slate-500">
              Analysis completed successfully
            </p>
          </div>
        </div>

        <a
          href={downloadUrl}
          download={`healthtrack-prediction-${result.id}.json`}
          className="inline-flex items-center gap-2 rounded-xl border border-teal-200 px-4 py-2.5 text-sm font-semibold text-teal-700 transition hover:bg-teal-50"
        >
          <Download size={16} />
          Save results
        </a>
      </div>

      <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
        <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
          Symptoms analyzed
        </p>

        <div className="flex flex-wrap gap-2">
          {result.symptoms.map((symptom) => (
            <span
              key={symptom}
              className="rounded-full bg-white px-3 py-1.5 text-xs font-medium text-slate-600"
            >
              {formatSymptom(symptom)}
            </span>
          ))}
        </div>
      </div>

      <div className="space-y-4">
        {result.predictions.map((prediction, index) => {
          const percentage = Math.max(
            0,
            Math.min(100, prediction.score * 100)
          );

          return (
            <div
              key={prediction.condition}
              className="rounded-2xl border border-slate-200 bg-white p-5"
            >
              <div className="mb-4 flex items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-slate-100 text-sm font-bold text-slate-600">
                    {index + 1}
                  </span>

                  <h3 className="font-semibold text-slate-900">
                    {prediction.condition}
                  </h3>
                </div>

                <span className="text-lg font-bold tabular-nums text-teal-700">
                  {percentage.toFixed(1)}%
                </span>
              </div>

              <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-teal-500 transition-all duration-700"
                  style={{ width: `${percentage}%` }}
                />
              </div>

              <p className="mt-2 text-xs text-slate-400">
                Model score
              </p>
            </div>
          );
        })}
      </div>

      <div className="rounded-xl border border-amber-200 bg-amber-50 p-4">
        <div className="mb-2 flex items-center gap-2 text-amber-900">
          <Activity size={18} />
          <p className="text-sm font-semibold">Important medical disclaimer</p>
        </div>

        <p className="text-sm leading-6 text-amber-900/80">
          {result.disclaimer}
        </p>
      </div>

      <p className="text-xs text-slate-400">
        Prediction ID: {result.id} ·{" "}
        {new Date(result.created_at).toLocaleString()}
      </p>
    </section>
  );
}
