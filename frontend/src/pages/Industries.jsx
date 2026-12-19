import { Link } from "react-router-dom";
import { INDUSTRIES, INDUSTRY_PHOTOS } from "@/data/site";
import { INDUSTRY_ICONS as ICONS } from "@/data/industryIcons";
import { PageHero } from "@/components/site/PageHero";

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
            const photo = INDUSTRY_PHOTOS[name];
            return (
              <div key={name} className="bg-white group hover:bg-[var(--navy)] transition-colors" data-testid={`industry-${i}`}>
                {photo ? <div className="aspect-[4/3] overflow-hidden"><img src={`/industries/${photo}.webp`} alt={name} loading="lazy" className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" /></div>
                  : <div className="aspect-[4/3] bg-[var(--navy-deep)] grid-bg flex items-center justify-center"><Icon size={56} className="text-[var(--green)] opacity-80" /></div>}
                <div className="p-7">
                  <Icon className="text-[var(--green)]" />
                  <p className="mt-4 font-display text-2xl font-semibold text-[var(--navy)] group-hover:text-white transition-colors">{name}</p>
                </div>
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
