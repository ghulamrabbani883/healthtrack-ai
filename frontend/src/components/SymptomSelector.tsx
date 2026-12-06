
import { Search, X } from "lucide-react";
import { useMemo, useState } from "react";

interface SymptomSelectorProps {
  symptoms: string[];
  selectedSymptoms: string[];
  onChange: (symptoms: string[]) => void;
  disabled?: boolean;
}

function formatSymptom(symptom: string): string {
  return symptom
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

export default function SymptomSelector({
  symptoms,
  selectedSymptoms,
  onChange,
  disabled = false,
}: SymptomSelectorProps) {
  const [search, setSearch] = useState("");

  const filteredSymptoms = useMemo(() => {
    const query = search.trim().toLowerCase();

    if (!query) return symptoms;

    return symptoms.filter((symptom) =>
      formatSymptom(symptom).toLowerCase().includes(query)
    );
  }, [symptoms, search]);

  function toggleSymptom(symptom: string) {
    if (disabled) return;

    if (selectedSymptoms.includes(symptom)) {
      onChange(selectedSymptoms.filter((item) => item !== symptom));
    } else {
      onChange([...selectedSymptoms, symptom]);
    }
  }

  function removeSymptom(symptom: string) {
    onChange(selectedSymptoms.filter((item) => item !== symptom));
  }

  return (
    <section className="space-y-5">
      <div>
        <label className="mb-2 block text-sm font-semibold text-slate-700">
          Search symptoms
        </label>

        <div className="relative">
          <Search
            size={18}
            className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"
          />

          <input
            type="text"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search fever, headache, cough..."
            disabled={disabled}
            className="w-full rounded-xl border border-slate-200 bg-white py-3 pl-11 pr-4 text-sm outline-none transition focus:border-teal-500 focus:ring-4 focus:ring-teal-500/10 disabled:opacity-50"
          />
        </div>
      </div>

      <div>
        <div className="mb-3 flex items-center justify-between">
          <p className="text-sm font-semibold text-slate-700">
            Available symptoms
          </p>
          <span className="text-xs text-slate-400">
            {filteredSymptoms.length} available
          </span>
        </div>

        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {filteredSymptoms.map((symptom) => {
            const selected = selectedSymptoms.includes(symptom);

            return (
              <button
                key={symptom}
                type="button"
                disabled={disabled}
                onClick={() => toggleSymptom(symptom)}
                aria-pressed={selected}
                className={`rounded-xl border px-3 py-3 text-left text-sm transition disabled:cursor-not-allowed disabled:opacity-50 ${
                  selected
                    ? "border-teal-500 bg-teal-50 font-semibold text-teal-800"
                    : "border-slate-200 bg-white text-slate-600 hover:border-teal-300 hover:bg-slate-50"
                }`}
              >
                <span className="mr-2 inline-block">
                  {selected ? "✓" : "+"}
                </span>
                {formatSymptom(symptom)}
              </button>
            );
          })}
        </div>

        {filteredSymptoms.length === 0 && (
          <p className="rounded-xl bg-slate-50 p-4 text-center text-sm text-slate-500">
            No matching symptoms found.
          </p>
        )}
      </div>

      <div>
        <div className="mb-3 flex items-center justify-between">
          <p className="text-sm font-semibold text-slate-700">
            Selected symptoms
          </p>

          <span className="rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-700">
            {selectedSymptoms.length} selected
          </span>
        </div>

        {selectedSymptoms.length === 0 ? (
          <p className="rounded-xl border border-dashed border-slate-300 p-4 text-sm text-slate-400">
            Your selected symptoms will appear here.
          </p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {selectedSymptoms.map((symptom) => (
              <span
                key={symptom}
                className="inline-flex items-center gap-2 rounded-full bg-teal-50 px-3 py-2 text-sm font-medium text-teal-800"
              >
                {formatSymptom(symptom)}

                <button
                  type="button"
                  onClick={() => removeSymptom(symptom)}
                  disabled={disabled}
                  aria-label={`Remove ${formatSymptom(symptom)}`}
                  className="text-teal-700 hover:text-red-600 disabled:opacity-50"
                >
                  <X size={14} />
                </button>
              </span>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
