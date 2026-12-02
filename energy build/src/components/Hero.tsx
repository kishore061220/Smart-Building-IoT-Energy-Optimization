import { Terminal, FileDown, Gauge } from "lucide-react";
import CodeBlock from "./CodeBlock";

export default function Hero() {
  return (
    <section id="top" className="relative overflow-hidden border-b border-slate-800/60">
      <div
        className="pointer-events-none absolute inset-0 opacity-40"
        style={{
          backgroundImage:
            "radial-gradient(circle at 20% 20%, rgba(16,185,129,0.25), transparent 40%), radial-gradient(circle at 80% 0%, rgba(45,212,191,0.18), transparent 35%)",
        }}
      />
      <div className="relative mx-auto max-w-7xl px-5 py-16 sm:py-20">
        <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
          <Gauge className="h-3.5 w-3.5" />
          MCA Research Mini Project · Python · Scikit-learn · SHAP
        </div>
        <h1 className="max-w-4xl text-3xl font-bold tracking-tight text-slate-50 sm:text-5xl">
          Dataset of IoT-Based Energy and Environmental Parameters:
          <span className="text-emerald-400"> A Smart Building Infrastructure 2.0</span>
        </h1>
        <p className="mt-4 max-w-2xl text-sm text-slate-400 sm:text-base">
          Data Analysis and Predictive Modeling for Smart Building Energy Optimization — a complete,
          runnable Python research pipeline: automatic dataset detection, data-quality analysis,
          exploratory &amp; statistical analysis, time-series patterns, Isolation Forest anomaly
          detection, multi-model regression, SHAP explainability and an auto-generated research report.
        </p>

        <div className="mt-8 grid gap-4 sm:grid-cols-3">
          <StatCard label="Pipeline stages" value="10" />
          <StatCard label="ML models compared" value="4" />
          <StatCard label="Auto-generated outputs" value="20+" />
        </div>

        <div className="mt-10 grid gap-4 lg:grid-cols-2">
          <div>
            <p className="mb-2 flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-slate-400">
              <Terminal className="h-3.5 w-3.5" /> Run the full pipeline
            </p>
            <CodeBlock code={"cd smart_building_iot_analysis\npip install -r requirements.txt\npython main.py"} />
          </div>
          <div>
            <p className="mb-2 flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-slate-400">
              <FileDown className="h-3.5 w-3.5" /> Launch the optional dashboard
            </p>
            <CodeBlock code={"streamlit run dashboard.py"} />
          </div>
        </div>
      </div>
    </section>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 px-5 py-4">
      <div className="text-2xl font-bold text-emerald-400">{value}</div>
      <div className="text-xs text-slate-400">{label}</div>
    </div>
  );
}
