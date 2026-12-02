import SectionHeading from "./SectionHeading";
import CodeBlock from "./CodeBlock";
import { architectureTree } from "../data/projectContent";

export default function Architecture() {
  return (
    <section id="architecture" className="border-t border-slate-800/60 bg-slate-900/30">
      <div className="mx-auto max-w-7xl px-5 py-16">
        <SectionHeading
          eyebrow="02 · Project Architecture"
          title="Beginner-friendly, modular folder structure"
          description="Each analysis concern lives in its own file inside src/, imported and orchestrated by main.py. The same functions are reused by the Jupyter notebook and the Streamlit dashboard."
        />
        <CodeBlock code={architectureTree} label="smart_building_iot_analysis/" />
      </div>
    </section>
  );
}
