import SectionHeading from "./SectionHeading";
import { outputFiles } from "../data/projectContent";
import { FileSpreadsheet } from "lucide-react";

export default function OutputsTable() {
  return (
    <section id="outputs" className="mx-auto max-w-7xl px-5 py-16">
      <SectionHeading
        eyebrow="05 · Generated Outputs"
        title="Every artifact main.py saves to disk"
        description="Tables land in outputs/tables/, charts in outputs/figures/, trained models in outputs/models/, and the final report in outputs/reports/."
      />

      <div className="overflow-hidden rounded-xl border border-slate-800">
        <table className="w-full border-collapse text-left text-sm">
          <thead className="bg-slate-900/70 text-slate-300">
            <tr>
              <th className="px-4 py-3 font-semibold">Output path</th>
              <th className="px-4 py-3 font-semibold">Description</th>
            </tr>
          </thead>
          <tbody>
            {outputFiles.map((row, i) => (
              <tr
                key={row.path}
                className={i % 2 === 0 ? "bg-slate-950/40" : "bg-slate-900/30"}
              >
                <td className="whitespace-nowrap px-4 py-3 font-mono text-xs text-emerald-300">
                  <span className="inline-flex items-center gap-2">
                    <FileSpreadsheet className="h-3.5 w-3.5 text-slate-500" />
                    {row.path}
                  </span>
                </td>
                <td className="px-4 py-3 text-slate-400">{row.desc}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
