import { Link } from "react-router-dom";
import { ArrowRight, ShieldCheck, Crosshair, Factory, Wrench, Download } from "lucide-react";
import { TAGLINE } from "@/data/site";
import { useSiteContent } from "@/components/site/SiteContentProvider";
import { TrustSection } from "@/components/site/TrustSection";

const PILLARS = [
  [Crosshair, "Technical Precision", "Calibration gas standards and regulators built to application-specific requirements."],
  [ShieldCheck, "Safety Assured", "Product reliability and safety at the core of every gas-handling solution."],
  [Factory, "In-house + Partner Manufacturing", "In-house capabilities combined with established manufacturing partnerships."],
  [Wrench, "Application Support", "Solutions shaped by highly experienced industry professionals."],
];

export default function Home() {
  const { BROCHURE_URL, CERGAZ_LOGO, PRODUCTS, home } = useSiteContent();
  return (
    <>
      <section className="home-hero text-white overflow-hidden" data-testid="home-hero">
        <div className="max-w-7xl mx-auto px-5 lg:px-8 py-16 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 fade-up">
            <p className="hero-eyebrow">{TAGLINE}</p>
            <h1 className="mt-5 text-4xl sm:text-5xl lg:text-6xl font-semibold leading-[1.05]" data-testid="home-title">{home.heading}</h1>
            <p className="mt-6 text-base sm:text-lg text-slate-300 max-w-xl leading-relaxed">
              {home.description}
            </p>
            <div className="mt-9 flex flex-wrap gap-4">
              <Link to="/contact" className="button-primary" data-testid="hero-quote-btn">{home.actionLabel} <ArrowRight size={18} /></Link>
              <Link to="/products" className="button-secondary" data-testid="hero-products-btn">Explore CERGAZ Products</Link>
            </div>
            <a href={BROCHURE_URL} target="_blank" rel="noopener noreferrer" className="hero-download" data-testid="hero-brochure-btn"><Download size={16} /> Download Brochure</a>
          </div>
          <div className="lg:col-span-5 relative fade-up" style={{ animationDelay: "0.15s" }}>
            <div className="hero-image">
              <img src="/products/cover-range.webp" alt="CERGAZ calibration gas cylinders, regulators and sampling cylinders" className="w-full aspect-[4/3] object-cover" />
              <div className="hero-image-caption"><img src={CERGAZ_LOGO} alt="CERGAZ" /><span>Calibration gas & gas-handling solutions</span></div>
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
          {PRODUCTS.slice(0, 4).map((p) => (
            <a key={p.slug} href={`/products#${p.slug}`} className="group bg-white border border-slate-200 hover:border-[var(--navy)] transition-colors" data-testid={`featured-${p.slug}`}>
              <div className="aspect-square bg-white overflow-hidden">{p.image ? <img src={p.image} alt={p.name} className="w-full h-full object-contain p-4 group-hover:scale-105 transition-transform duration-500" /> : <div className="h-full grid place-items-center text-slate-500">Image unavailable</div>}</div>
              <div className="p-5 border-t border-slate-100">
                <p className="text-[10px] font-mono uppercase tracking-widest text-slate-500">{p.category}</p>
                <h3 className="mt-1 text-xl font-semibold text-[var(--navy)]">{p.name}</h3>
              </div>
            </a>
          ))}
        </div>
      </section>

      <TrustSection />

      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20">
        <div className="bg-[var(--navy)] text-white p-10 lg:p-14 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div>
            <h2 className="text-4xl font-semibold">{home.promotionHeading}</h2>
            <p className="mt-2 text-blue-100">{home.promotionDescription}</p>
          </div>
          <Link to="/contact" className="bg-[var(--green)] hover:bg-[#4b9a39] px-7 py-3.5 font-semibold shrink-0 transition-colors" data-testid="cta-quote-btn">{home.actionLabel}</Link>
        </div>
      </section>
    </>
  );
}
