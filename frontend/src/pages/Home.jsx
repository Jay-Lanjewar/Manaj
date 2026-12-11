import { Link } from "react-router-dom";
import { ArrowRight, ShieldCheck, Crosshair, Factory, Wrench } from "lucide-react";
import { CERGAZ_LOGO, INDUSTRIES, PRODUCTS, TAGLINE } from "@/data/site";

const PILLARS = [
  [Crosshair, "Technical Precision", "Calibration gas standards and regulators built to application-specific requirements."],
  [ShieldCheck, "Safety Assured", "Product reliability and safety at the core of every gas-handling solution."],
  [Factory, "In-house + Partner Manufacturing", "In-house capabilities combined with established manufacturing partnerships."],
  [Wrench, "Application Support", "Solutions shaped by highly experienced industry professionals."],
];

export default function Home() {
  return (
    <>
      <section className="bg-[var(--navy-deep)] grid-bg text-white overflow-hidden" data-testid="home-hero">
        <div className="max-w-7xl mx-auto px-5 lg:px-8 py-16 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 fade-up">
            <p className="eyebrow">{TAGLINE}</p>
            <h1 className="mt-5 text-4xl sm:text-5xl lg:text-6xl font-semibold leading-[1.05]" data-testid="home-title">Manaj Advanced Materials LLP</h1>
            <p className="mt-6 text-base sm:text-lg text-slate-300 max-w-xl leading-relaxed">
              A specialty gas and gas-handling solutions company — and the company behind <span className="text-white font-semibold">CERGAZ</span>, our specialist brand for calibration gas standards and gas-handling equipment.
            </p>
            <div className="mt-9 flex flex-wrap gap-4">
              <Link to="/contact" className="bg-[var(--green)] hover:bg-[#4b9a39] text-white font-semibold px-7 py-3.5 inline-flex items-center gap-2 transition-colors" data-testid="hero-quote-btn">Request a Quote <ArrowRight size={18} /></Link>
              <Link to="/products" className="border border-white/30 hover:border-white text-white px-7 py-3.5 transition-colors" data-testid="hero-products-btn">Explore CERGAZ Products</Link>
            </div>
          </div>
          <div className="lg:col-span-5 relative fade-up" style={{ animationDelay: "0.15s" }}>
            <div className="bg-white p-3 shadow-2xl">
              <img src="/products/cal-display.webp" alt="CERGAZ calibration gas cylinders" className="w-full aspect-[4/3] object-cover" />
            </div>
            <div className="absolute -bottom-6 -left-4 bg-white px-5 py-3 shadow-xl border-l-4 border-[var(--green)]">
              <p className="text-[10px] font-mono uppercase tracking-widest text-slate-500">A brand of Manaj</p>
              <img src={CERGAZ_LOGO} alt="CERGAZ" className="h-8 mt-1" />
            </div>
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20">
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-px bg-slate-200 border border-slate-200">
        {PILLARS.map(([Icon, t, d]) => (
          <div key={t} className="bg-white p-7">
            <Icon className="text-[var(--green)]" />
            <h3 className="mt-4 text-2xl font-semibold text-[var(--navy)]">{t}</h3>
            <p className="mt-2 text-sm text-slate-600 leading-relaxed">{d}</p>
          </div>
        ))}
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-5 lg:px-8 pb-20" data-testid="featured-products">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-10">
          <div>
            <p className="eyebrow">CERGAZ — Products & Solutions</p>
            <h2 className="mt-3 text-4xl font-semibold text-[var(--navy)]">Featured Products</h2>
          </div>
          <Link to="/products" className="text-[var(--navy)] font-medium inline-flex items-center gap-1 hover:gap-2 transition-all">View full range <ArrowRight size={16} /></Link>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {[1, 3, 5, 7].map((i) => PRODUCTS[i]).map((p) => (
            <a key={p.slug} href={`/products#${p.slug}`} className="group bg-white border border-slate-200 hover:border-[var(--navy)] transition-colors" data-testid={`featured-${p.slug}`}>
              <div className="aspect-square bg-white overflow-hidden"><img src={p.image} alt={p.name} className="w-full h-full object-contain p-4 group-hover:scale-105 transition-transform duration-500" /></div>
              <div className="p-5 border-t border-slate-100">
                <p className="text-[10px] font-mono uppercase tracking-widest text-slate-500">{p.category}</p>
                <h3 className="mt-1 text-xl font-semibold text-[var(--navy)]">{p.name}</h3>
              </div>
            </a>
          ))}
        </div>
      </section>

      <section className="bg-white border-y border-slate-200 py-20">
        <div className="max-w-7xl mx-auto px-5 lg:px-8 grid lg:grid-cols-3 gap-10">
          <div>
            <p className="eyebrow">Industries Served</p>
            <h2 className="mt-3 text-4xl font-semibold text-[var(--navy)]">Gas standards for a safer, cleaner, more efficient world</h2>
            <Link to="/industries" className="mt-6 inline-flex items-center gap-1 text-[var(--navy)] font-medium">All industries <ArrowRight size={16} /></Link>
          </div>
          <div className="lg:col-span-2 flex flex-wrap gap-3 content-start">
            {INDUSTRIES.map((i) => <span key={i} className="border border-slate-300 px-4 py-2 text-sm text-slate-700 hover:border-[var(--green)] hover:text-[var(--navy)] transition-colors">{i}</span>)}
          </div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20">
        <div className="bg-[var(--navy)] text-white p-10 lg:p-14 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div>
            <h2 className="text-4xl font-semibold">Need a custom calibration gas mixture?</h2>
            <p className="mt-2 text-blue-100">Share your application, components and concentrations — our team will respond with a solution.</p>
          </div>
          <Link to="/contact" className="bg-[var(--green)] hover:bg-[#4b9a39] px-7 py-3.5 font-semibold shrink-0 transition-colors" data-testid="cta-quote-btn">Request a Quote</Link>
        </div>
      </section>
    </>
  );
}
