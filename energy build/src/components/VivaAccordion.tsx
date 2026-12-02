import { useState } from "react";
import { ChevronDown, GraduationCap } from "lucide-react";
import SectionHeading from "./SectionHeading";
import { vivaQuestions } from "../data/projectContent";
import { cn } from "../utils/cn";

export default function VivaAccordion() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <section id="viva" className="border-t border-slate-800/60 bg-slate-900/30">
      <div className="mx-auto max-w-5xl px-5 py-16">
        <SectionHeading
          eyebrow="08 · Viva Preparation"
          title="Likely faculty viva questions & concise answers"
          description="A quick-reference set of questions covering methodology, statistics, ML, and explainability choices made in this project."
        />

        <div className="mb-6 flex items-center gap-2 text-sm text-slate-400">
          <GraduationCap className="h-4 w-4 text-emerald-400" />
          {vivaQuestions.length} questions included
        </div>

        <div className="space-y-3">
          {vivaQuestions.map((item, idx) => {
            const isOpen = openIndex === idx;
            return (
              <div
                key={item.q}
                className="overflow-hidden rounded-xl border border-slate-800 bg-slate-950/60"
              >
                <button
                  onClick={() => setOpenIndex(isOpen ? null : idx)}
                  className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left"
                >
                  <span className="text-sm font-medium text-slate-200">
                    <span className="mr-2 text-emerald-400">Q{idx + 1}.</span>
                    {item.q}
                  </span>
                  <ChevronDown
                    className={cn(
                      "h-4 w-4 shrink-0 text-slate-500 transition-transform",
                      isOpen && "rotate-180 text-emerald-400"
                    )}
                  />
                </button>
                {isOpen && (
                  <div className="border-t border-slate-800 px-5 py-4 text-sm text-slate-400">
                    {item.a}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
