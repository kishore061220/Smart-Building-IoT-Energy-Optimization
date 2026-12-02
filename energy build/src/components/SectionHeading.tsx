export default function SectionHeading({
  eyebrow,
  title,
  description,
}: {
  eyebrow: string;
  title: string;
  description?: string;
}) {
  return (
    <div className="mb-10 max-w-3xl">
      <p className="mb-2 text-xs font-semibold uppercase tracking-widest text-emerald-400">{eyebrow}</p>
      <h2 className="text-2xl font-bold tracking-tight text-slate-50 sm:text-3xl">{title}</h2>
      {description && <p className="mt-3 text-sm text-slate-400 sm:text-base">{description}</p>}
    </div>
  );
}
