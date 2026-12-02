import SectionHeading from "./SectionHeading";
import CodeBlock from "./CodeBlock";
import { installSteps } from "../data/projectContent";

export default function InstallSteps() {
  return (
    <section id="install" className="mx-auto max-w-7xl px-5 py-16">
      <SectionHeading
        eyebrow="03 · Installation & Setup"
        title="From a fresh VS Code window to a finished report"
        description="Windows-compatible commands only — no absolute paths, no manual code edits required."
      />

      <div className="grid gap-5 lg:grid-cols-2">
        {installSteps.map((step) => (
          <div key={step.title} className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
            <h3 className="mb-3 text-sm font-semibold text-slate-200">{step.title}</h3>
            <CodeBlock code={step.code} />
          </div>
        ))}
      </div>

      <div className="mt-6 rounded-xl border border-sky-500/30 bg-sky-500/5 p-5 text-sm text-slate-300">
        <strong className="text-sky-300">Dataset placement:</strong> put your IoT dataset file
        (<code className="text-emerald-300">.csv</code>, <code className="text-emerald-300">.xlsx</code>{" "}
        or <code className="text-emerald-300">.xls</code>) inside{" "}
        <code className="rounded bg-slate-800 px-1.5 py-0.5 text-emerald-300">data/raw/</code>. No renaming
        or code edits are needed — <code className="text-emerald-300">main.py</code> automatically finds
        and analyzes it. If the folder is empty, a clearly-labeled synthetic demo dataset is generated
        automatically so the pipeline is runnable immediately.
      </div>
    </section>
  );
}
