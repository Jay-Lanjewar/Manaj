import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { INDUSTRIES } from "@/data/site";
import { INDUSTRY_ICONS } from "@/data/industryIcons";

const FACTS = [
  ["14", "Industries served"],
  ["8", "CERGAZ product lines"],
  ["400 bar", "Max. inlet on piston regulators"],
  ["ppb–%", "Calibration gas concentrations"],
];

export const TrustSection = () => (
  <section className="bg-white border-y border-slate-200 py-20" data-testid="trust-section">
    <div className="max-w-7xl mx-auto px-5 lg:px-8">
      <div className="grid lg:grid-cols-3 gap-10 items-end">
        <div className="lg:col-span-2">
          <p className="eyebrow">Industries we serve</p>
          <h2 className="mt-3 text-4xl font-semibold text-[var(--navy)]">Trusted where measurement accuracy and safety matter most</h2>
          <p className="mt-3 text-slate-600 max-w-2xl">From refinery gas analysers to emission monitoring and laboratory instruments, CERGAZ products support calibration and gas handling across critical industries.</p>
        </div>
        <Link to="/industries" className="text-[var(--navy)] font-medium inline-flex items-center gap-1 hover:gap-2 transition-all lg:justify-self-end" data-testid="trust-industries-link">All industries <ArrowRight size={16} /></Link>
      </div>
      <div className="mt-10 grid grid-cols-2 md:grid-cols-4 gap-px bg-slate-200 border border-slate-200" data-testid="trust-facts">
        {FACTS.map(([v, l]) => (
          <div key={l} className="bg-[var(--navy-deep)] text-white p-6">
            <p className="font-display text-4xl font-semibold text-[var(--green)]">{v}</p>
            <p className="mt-1 text-sm text-slate-300">{l}</p>
          </div>
        ))}
      </div>
      <div className="mt-px grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-px bg-slate-200 border border-t-0 border-slate-200">
        {INDUSTRIES.map((name, i) => {
          const Icon = INDUSTRY_ICONS[i];
          return (
            <div key={name} className="bg-white p-4 flex flex-col items-start gap-3 group hover:bg-slate-50 transition-colors" data-testid={`trust-industry-${i}`}>
              <Icon size={22} className="text-[var(--navy)] group-hover:text-[var(--green)] transition-colors" />
              <span className="text-xs font-medium text-slate-700 leading-snug">{name}</span>
            </div>
          );
        })}
      </div>
    </div>
  </section>
);
