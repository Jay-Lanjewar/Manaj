import { Link } from "react-router-dom";
import { PageHero } from "@/components/site/PageHero";

const POINTS = [
  ["Technical precision", "Calibration gas standards and regulators engineered to application-specific requirements, including low-concentration ppm/ppb mixtures."],
  ["Tested hardware", "Double ended sampling cylinders are hydrostatic and leak tested; piston regulators are designed for bubble-tight leak integrity."],
  ["Proven materials", "SS316 / SS316L wetted construction across SS and piston regulators and sampling cylinders, with Monel, Inconel and Hastelloy options on request."],
  ["Built-in safety", "SS regulators include an SS316 safety relief valve (set at 12 bar) and a 100 micron inlet filter. Oxygen cleaning is available for piston regulators."],
  ["Order-specific verification", "Gauge ranges, pressure limits and connection standards are confirmed against each specific order configuration before supply."],
  ["Warranty", "CERGAZ fixed flow, dial-a-flow and demand flow regulators carry a 12-month warranty."],
];

export default function Quality() {
  return (
    <>
      <PageHero eyebrow="Quality & Safety" title="Precision Engineered. Safety Assured.">
        Technical precision, product reliability and safety are the focus of every CERGAZ product supplied by Manaj Advanced Materials LLP.
      </PageHero>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20 grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {POINTS.map(([t, d], i) => (
          <div key={t} className="bg-white border border-slate-200 p-7 border-t-4 border-t-[var(--navy)]" data-testid={`quality-point-${i}`}>
            <p className="font-mono text-xs text-[var(--green)]">0{i + 1}</p>
            <h3 className="mt-2 text-2xl font-semibold text-[var(--navy)]">{t}</h3>
            <p className="mt-3 text-sm text-slate-600 leading-relaxed">{d}</p>
          </div>
        ))}
      </section>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 pb-20">
        <Link to="/contact" className="bg-[var(--navy)] text-white px-7 py-3.5 font-semibold hover:bg-[var(--navy-deep)] transition-colors">Request Technical Details</Link>
      </section>
    </>
  );
}
