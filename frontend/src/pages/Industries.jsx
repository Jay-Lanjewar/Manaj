import { Link } from "react-router-dom";
import { Flame, Factory, Fuel, FlaskConical, Leaf, Pill, HeartPulse, Car, Cpu, Zap, Plane, Microscope, Snowflake, UtensilsCrossed } from "lucide-react";
import { INDUSTRIES } from "@/data/site";
import { PageHero } from "@/components/site/PageHero";

const ICONS = [Flame, Factory, Fuel, FlaskConical, Leaf, Pill, HeartPulse, Car, Cpu, Zap, Plane, Microscope, Snowflake, UtensilsCrossed];

export default function Industries() {
  return (
    <>
      <PageHero eyebrow="Industries Served" title="Precision gas standards & gas-handling equipment across industries">
        For a safer, cleaner and more efficient world.
      </PageHero>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20">
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-px bg-slate-200 border border-slate-200">
          {INDUSTRIES.map((name, i) => {
            const Icon = ICONS[i];
            return (
              <div key={name} className="bg-white p-7 group hover:bg-[var(--navy)] transition-colors" data-testid={`industry-${i}`}>
                <Icon className="text-[var(--green)]" />
                <p className="mt-4 font-display text-2xl font-semibold text-[var(--navy)] group-hover:text-white transition-colors">{name}</p>
              </div>
            );
          })}
        </div>
        <div className="mt-14 text-center">
          <Link to="/contact" className="bg-[var(--green)] hover:bg-[#4b9a39] text-white font-semibold px-8 py-3.5 transition-colors" data-testid="industries-quote-btn">Discuss Your Application</Link>
        </div>
      </section>
    </>
  );
}
