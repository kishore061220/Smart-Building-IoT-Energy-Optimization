import SectionHeading from "./SectionHeading";
import { pipelineStages } from "../data/projectContent";

export default function PipelineTimeline() {
  return (
    <section id="pipeline" className="border-t border-slate-800/60 bg-slate-900/30">
      <div className="mx-auto max-w-7xl px-5 py-16">
        <SectionHeading
          eyebrow="04 · Execution Pipeline"
          title="What happens when you run python main.py"
          description="Ten clearly logged stages, each wrapped in error handling so an optional-library issue (e.g. SHAP or XGBoost) never crashes the whole run."
        />

        <div className="relative">
          <div className="absolute left-[18px] top-2 bottom-2 hidden w-px bg-slate-800 sm:block" />
          <div className="space-y-4">
            {pipelineStages.map((stage) => (
              <div key={stage.step} className="relative flex gap-4 sm:pl-0">
                <div className="hidden h-9 w-9 shrink-0 items-center justify-center rounded-full border border-emerald-500/40 bg-slate-950 text-[11px] font-semibold text-emerald-400 sm:flex">
                  {stage.step.split("/")[0]}
                </div>
                <div className="flex-1 rounded-xl border border-slate-800 bg-slate-950/60 p-4">
                  <div className="mb-1 flex items-center gap-2">
                    <span className="rounded bg-emerald-500/10 px-2 py-0.5 text-[11px] font-semibold text-emerald-400">
                      {stage.step}
                    </span>
                    <h3 className="text-sm font-semibold text-slate-100">{stage.title}</h3>
                  </div>
                  <p className="text-sm text-slate-400">{stage.detail}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
