import { HelpCircle } from "lucide-react";
import SectionHeading from "./SectionHeading";
import { researchQuestions } from "../data/projectContent";

export default function ResearchQuestions() {
  return (
    <section id="research" className="mx-auto max-w-7xl px-5 py-16">
      <SectionHeading
        eyebrow="07 · Research Questions"
        title="Explicitly addressed with real computed results"
        description="The final report answers each question using the actual numbers produced during that run — never invented."
      />

      <div className="grid gap-4 lg:grid-cols-2">
        {researchQuestions.map((rq) => (
          <div key={rq.id} className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
            <div className="mb-2 flex items-center gap-2">
              <span className="rounded-md bg-emerald-500/10 px-2 py-0.5 text-xs font-bold text-emerald-400">
                {rq.id}
              </span>
              <HelpCircle className="h-4 w-4 text-slate-500" />
            </div>
            <p className="mb-2 text-sm font-medium text-slate-200">{rq.q}</p>
            <p className="text-sm text-slate-400">{rq.a}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
