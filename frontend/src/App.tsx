
import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  AlertCircle,
  BrainCircuit,
  HeartPulse,
  LoaderCircle,
  RefreshCw,
  ShieldCheck,
} from "lucide-react";

import SymptomSelector from "./components/SymptomSelector";
import PredictionResults from "./components/PredictionResults";
import HistoryPanel from "./components/HistoryPanel";

import {
  checkBackendHealth,
  fetchPredictionHistory,
  fetchSymptoms,
  getApiErrorMessage,
  predictConditions,
} from "./services/api";

import type {
  HealthResponse,
  PredictionHistoryItem,
  PredictionResponse,
} from "./types/health";

const URGENT_SYMPTOMS = [
  "chest_discomfort",
  "shortness_of_breath",
];

function App() {
  const [symptoms, setSymptoms] = useState<string[]>([]);
  const [selectedSymptoms, setSelectedSymptoms] = useState<string[]>([]);
  const [result, setResult] = useState<PredictionResponse | null>(null);

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [backendError, setBackendError] = useState<string | null>(null);

  const [predictionLoading, setPredictionLoading] = useState(false);
  const [symptomsLoading, setSymptomsLoading] = useState(true);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [predictionError, setPredictionError] = useState<string | null>(null);

  const [history, setHistory] = useState<PredictionHistoryItem[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState<string | null>(null);

  const hasUrgentSymptom = selectedSymptoms.some((symptom) =>
    URGENT_SYMPTOMS.includes(symptom)
  );

  const backendReady =
    health?.status === "healthy" && health.model_loaded === true;

  // Fetch saved prediction history.
  const loadHistory = useCallback(async () => {
    setHistoryLoading(true);
    setHistoryError(null);

    try {
      const response = await fetchPredictionHistory(10, 0);
      setHistory(response.items);
    } catch (error) {
      setHistoryError(
        getApiErrorMessage(error, "Unable to load prediction history.")
      );
    } finally {
      setHistoryLoading(false);
    }
  }, []);

  // Load backend status and available symptoms.
  const loadInitialData = useCallback(async () => {
    try {
      const healthResponse = await checkBackendHealth();
      setHealth(healthResponse);

      if (!healthResponse.model_loaded) {
        throw new Error("The prediction model is not loaded.");
      }

      const availableSymptoms = await fetchSymptoms();
      setSymptoms(availableSymptoms);

      setBackendError(null);
    } catch (error) {
      setHealth(null);
      setBackendError(
        getApiErrorMessage(
          error,
          "Unable to connect to the HealthTrack backend."
        )
      );
    } finally {
      setSymptomsLoading(false);
    }

    await loadHistory();
  }, [loadHistory]);

  // Initial application data loading.
  useEffect(() => {
    const timer = window.setTimeout(() => {
    void loadInitialData();
  }, 0);

  return () => window.clearTimeout(timer);
  }, [loadInitialData]);

  // Retry backend connection from the user interaction.
  function handleRetry() {
    setSymptomsLoading(true);
    setHistoryLoading(true);
    setBackendError(null);

    void loadInitialData();
  }

  function handleSymptomsChange(nextSymptoms: string[]) {
    setSelectedSymptoms(nextSymptoms);
    setValidationError(null);
    setPredictionError(null);
  }

  async function handlePrediction() {
    setValidationError(null);
    setPredictionError(null);

    if (selectedSymptoms.length === 0) {
      setValidationError("Please enter at least one symptom");
      return;
    }

    if (hasUrgentSymptom) {
      setPredictionError(
        "This app cannot assess potentially urgent symptoms. Seek urgent medical care rather than relying on an AI prediction."
      );
      return;
    }

    setPredictionLoading(true);
    setResult(null);

    try {
      const prediction = await predictConditions({
        symptoms: selectedSymptoms,
      });

      setResult(prediction);
      await loadHistory();
    } catch (error) {
      setPredictionError(
        getApiErrorMessage(
          error,
          "Unable to predict conditions at this time"
        )
      );
    } finally {
      setPredictionLoading(false);
    }
  }

  function handleReset() {
    setSelectedSymptoms([]);
    setResult(null);
    setValidationError(null);
    setPredictionError(null);
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-teal-600 p-2.5 text-white">
              <HeartPulse size={24} />
            </div>

            <div>
              <h1 className="text-xl font-extrabold tracking-tight">
                HealthTrack <span className="text-teal-600">AI</span>
              </h1>
              <p className="text-xs text-slate-500">
                Experimental symptom analysis
              </p>
            </div>
          </div>

          <div
            className={`flex items-center gap-2 rounded-full px-3 py-2 text-xs font-semibold ${
              backendReady
                ? "bg-emerald-50 text-emerald-700"
                : "bg-red-50 text-red-700"
            }`}
          >
            <span
              className={`h-2 w-2 rounded-full ${
                backendReady ? "bg-emerald-500" : "bg-red-500"
              }`}
            />
            {backendReady ? "System online" : "System unavailable"}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-5 py-8 lg:px-8 lg:py-12">
        <section className="mb-8">
          <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-teal-50 px-3 py-1.5 text-xs font-semibold text-teal-700">
            <BrainCircuit size={15} />
            Machine learning powered
          </div>

          <h2 className="max-w-3xl text-3xl font-extrabold tracking-tight text-slate-900 sm:text-4xl">
            Understand your symptoms.
            <span className="text-teal-600"> Explore possibilities.</span>
          </h2>

          <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-500 sm:text-base">
            Select the symptoms you are experiencing to see candidate
            conditions suggested by our experimental machine learning model.
          </p>
        </section>

        {backendError && (
          <div className="mb-6 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
            <AlertCircle size={19} className="mt-0.5 shrink-0" />

            <div className="flex-1">
              <p className="font-semibold">Backend connection problem</p>
              <p className="mt-1">{backendError}</p>
            </div>

            <button
              type="button"
              onClick={handleRetry}
              className="inline-flex items-center gap-1 font-semibold"
            >
              <RefreshCw size={14} />
              Retry
            </button>
          </div>
        )}

        <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-3">
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7 lg:col-span-2">
            <div className="mb-6 flex items-center justify-between gap-3">
              <div>
                <h3 className="text-lg font-bold">Symptom assessment</h3>
                <p className="mt-1 text-sm text-slate-500">
                  Select all symptoms that apply.
                </p>
              </div>

              <div className="rounded-xl bg-teal-50 p-3 text-teal-700">
                <Activity size={22} />
              </div>
            </div>

            {symptomsLoading ? (
              <div className="flex items-center justify-center gap-3 py-16 text-sm text-slate-500">
                <LoaderCircle className="animate-spin" size={20} />
                Loading available symptoms...
              </div>
            ) : symptoms.length > 0 ? (
              <SymptomSelector
                symptoms={symptoms}
                selectedSymptoms={selectedSymptoms}
                onChange={handleSymptomsChange}
                disabled={predictionLoading || !backendReady}
              />
            ) : (
              <p className="rounded-xl bg-slate-50 p-5 text-sm text-slate-500">
                Symptoms could not be loaded. Check the backend connection and retry.
              </p>
            )}

            {validationError && (
              <p className="mt-4 rounded-xl bg-red-50 p-3 text-sm font-medium text-red-700">
                {validationError}
              </p>
            )}

            {hasUrgentSymptom && (
              <div className="mt-4 rounded-xl border border-red-300 bg-red-50 p-4 text-sm leading-6 text-red-800">
                <p className="font-bold">
                  Please prioritize urgent medical care.
                </p>
                <p className="mt-1">
                  Chest discomfort or significant difficulty breathing can
                  require urgent assessment. This application cannot evaluate
                  emergencies and will not generate a prediction for these
                  selected symptoms. If symptoms are severe, sudden, or
                  worsening, contact local emergency services.
                </p>
              </div>
            )}

            {predictionError && (
              <p className="mt-4 rounded-xl bg-red-50 p-3 text-sm text-red-700">
                {predictionError}
              </p>
            )}

            <div className="mt-7 flex flex-col gap-3 border-t border-slate-100 pt-6 sm:flex-row">
              <button
                type="button"
                onClick={handlePrediction}
                disabled={
                  predictionLoading ||
                  symptomsLoading ||
                  !backendReady ||
                  symptoms.length === 0 ||
                  hasUrgentSymptom
                }
                className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-teal-600 px-5 py-3.5 text-sm font-bold text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {predictionLoading ? (
                  <>
                    <LoaderCircle size={18} className="animate-spin" />
                    Analyzing symptoms...
                  </>
                ) : (
                  <>
                    <BrainCircuit size={18} />
                    Analyze symptoms
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={handleReset}
                disabled={predictionLoading}
                className="rounded-xl border border-slate-200 px-5 py-3.5 text-sm font-semibold text-slate-600 transition hover:bg-slate-50 disabled:opacity-50"
              >
                Clear selection
              </button>
            </div>
          </section>

          <aside className="space-y-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="mb-3 flex items-center gap-2 text-teal-700">
                <ShieldCheck size={20} />
                <h3 className="font-bold text-slate-900">Privacy & safety</h3>
              </div>

              <p className="text-sm leading-6 text-slate-500">
                Your prediction history is stored in the application's local
                SQLite database. This demo does not provide a patient account
                or private per-user history.
              </p>
            </div>

            <HistoryPanel
              items={history}
              loading={historyLoading}
              error={historyError}
              onRefresh={() => void loadHistory()}
            />
          </aside>
        </div>

        {result && (
          <section className="mt-8 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <PredictionResults result={result} />
          </section>
        )}

        <footer className="mt-12 border-t border-slate-200 py-6 text-center">
          <p className="text-xs leading-5 text-slate-400">
            HealthTrack AI is an educational prototype using synthetic
            training data. Its model scores are not clinically validated
            probabilities and must not be used for diagnosis or treatment.
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;
