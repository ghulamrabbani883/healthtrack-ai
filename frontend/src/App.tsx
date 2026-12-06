
import { useEffect, useState } from "react";
import { Activity, HeartPulse, Server } from "lucide-react";
import { checkBackendHealth } from "./services/api";

type BackendStatus = "checking" | "connected" | "disconnected";

function App() {
  const [status, setStatus] = useState<BackendStatus>("checking");

  useEffect(() => {
    let active = true;

    async function verifyConnection() {
      try {
        await checkBackendHealth();

        if (active) {
          setStatus("connected");
        }
      } catch {
        if (active) {
          setStatus("disconnected");
        }
      }
    }

    void verifyConnection();

    return () => {
      active = false;
    };
  }, []);

  const statusText = {
    checking: "Checking backend...",
    connected: "Backend connected",
    disconnected: "Backend unavailable",
  };

  return (
    <main className="min-h-screen flex items-center justify-center p-6">
      <section className="w-full max-w-xl rounded-2xl bg-white p-8 shadow-sm border border-slate-100">
        <div className="flex items-center gap-3 mb-8">
          <div className="rounded-xl bg-teal-50 p-3">
            <HeartPulse className="text-teal-600" size={30} />
          </div>

          <div>
            <h1 className="text-2xl font-bold text-slate-800">
              HealthTrack AI
            </h1>
            <p className="text-sm text-slate-500">
              AI-powered symptom analysis
            </p>
          </div>
        </div>

        <div className="rounded-xl bg-slate-50 p-5">
          <div className="flex items-center gap-3">
            <Server className="text-slate-500" />

            <div>
              <p className="font-semibold text-slate-700">
                API Connection
              </p>

              <p
                className={`text-sm ${
                  status === "connected"
                    ? "text-green-600"
                    : status === "disconnected"
                      ? "text-red-600"
                      : "text-slate-500"
                }`}
              >
                {statusText[status]}
              </p>
            </div>

            <Activity
              className="ml-auto text-teal-600"
              size={22}
            />
          </div>
        </div>

        <p className="mt-6 text-sm text-slate-500">
          Understand your symptoms better and explore
          potential health conditions.
        </p>

        <p className="mt-8 text-xs text-slate-400">
          Educational prototype. Not a medical diagnostic tool.
        </p>
      </section>
    </main>
  );
}

export default App;
