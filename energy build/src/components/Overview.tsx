import { CheckCircle2, FolderTree, AlertTriangle } from "lucide-react";
import SectionHeading from "./SectionHeading";
import { objectives } from "../data/projectContent";

export default function Overview() {
  return (
    <section id="overview" className="mx-auto max-w-7xl px-5 py-16">
      <SectionHeading
        eyebrow="01 · Project Overview"
        title="A complete, real (non-pseudo) implementation"
        description="Everything below is a genuine, runnable Python project delivered alongside this page. It automatically adapts to your dataset's actual column names instead of assuming a fixed schema."
      />

      <div className="grid gap-8 lg:grid-cols-5">
        <div className="lg:col-span-3">
          <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-slate-300">
            Main Objectives
          </h3>
          <ul className="grid gap-3 sm:grid-cols-2">
            {objectives.map((obj) => (
              <li
                key={obj}
                className="flex items-start gap-2 rounded-lg border border-slate-800 bg-slate-900/50 p-3 text-sm text-slate-300"
              >
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
                <span>{obj}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="lg:col-span-2 space-y-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
            <div className="mb-2 flex items-center gap-2 text-slate-100">
              <FolderTree className="h-4.5 w-4.5 text-emerald-400" />
              <h3 className="text-sm font-semibold">Where is the code?</h3>
            </div>
            <p className="text-sm text-slate-400">
              The full project lives at{" "}
              <code className="rounded bg-slate-800 px-1.5 py-0.5 text-emerald-300">
                smart_building_iot_analysis/
              </code>{" "}
              in this repository — open that folder in VS Code to run it. This web page is an
              interactive presentation of the project's architecture, methodology and results for
              your review and viva preparation.
            </p>
          </div>

          <div className="rounded-xl border border-amber-500/30 bg-amber-500/5 p-5">
            <div className="mb-2 flex items-center gap-2 text-amber-300">
              <AlertTriangle className="h-4.5 w-4.5" />
              <h3 className="text-sm font-semibold">No fabricated results</h3>
            </div>
            <p className="text-sm text-slate-400">
              Every table and chart produced by <code className="text-emerald-300">main.py</code> uses
              real values calculated from your dataset. If a required column is missing, the pipeline
              prints exactly what was found vs. what is missing instead of guessing.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
