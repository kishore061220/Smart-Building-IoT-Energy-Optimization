import { Code2, Rocket, ShieldAlert } from "lucide-react";

const futureScope = [
  "Real-time IoT streaming & MQTT integration",
  "Edge computing for on-device anomaly detection",
  "Reinforcement learning for adaptive HVAC optimization",
  "Digital twin simulation of the building",
  "Cloud deployment & continuous monitoring",
  "Automated energy-saving recommendations",
  "Federated learning across multiple buildings",
];

const limitations = [
  "Results depend on dataset size and IoT sensor quality",
  "Short temporal coverage limits seasonal/monthly conclusions",
  "Correlation does not imply causation (observational data)",
  "SHAP/XGBoost are optional and fall back gracefully if unavailable",
];

export default function Footer() {
  return (
    <footer className="border-t border-slate-800/60 bg-slate-950">
      <div className="mx-auto max-w-7xl px-5 py-14">
        <div className="grid gap-8 md:grid-cols-2">
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
            <div className="mb-3 flex items-center gap-2 text-emerald-400">
              <Rocket className="h-4.5 w-4.5" />
              <h3 className="text-sm font-semibold text-slate-200">Future Scope</h3>
            </div>
            <ul className="space-y-1.5 text-sm text-slate-400">
              {futureScope.map((item) => (
                <li key={item} className="flex gap-2">
                  <span className="text-emerald-500">›</span>
                  {item}
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
            <div className="mb-3 flex items-center gap-2 text-amber-400">
              <ShieldAlert className="h-4.5 w-4.5" />
              <h3 className="text-sm font-semibold text-slate-200">Limitations</h3>
            </div>
            <ul className="space-y-1.5 text-sm text-slate-400">
              {limitations.map((item) => (
                <li key={item} className="flex gap-2">
                  <span className="text-amber-500">›</span>
                  {item}
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-center justify-between gap-3 border-t border-slate-800 pt-6 text-xs text-slate-500 sm:flex-row">
          <p className="flex items-center gap-1.5">
            <Code2 className="h-3.5 w-3.5" />
            smart_building_iot_analysis/ — run with{" "}
            <code className="text-emerald-400">python main.py</code>
          </p>
          <p>MCA Research Mini Project · Smart Building Energy Analytics</p>
        </div>
      </div>
    </footer>
  );
}
