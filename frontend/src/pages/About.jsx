import { Link } from "react-router-dom";
import { BROCHURE_URL, CERGAZ_LOGO, MANAJ_LOGO } from "@/data/site";
import { PageHero } from "@/components/site/PageHero";

const CAPS = [
  "Calibration gas standards in refillable cylinders",
  "Disposable & portable calibration gas cylinders",
  "Flow regulators for C10-valve cylinders",
  "SS and high-pressure piston type pressure regulators",
  "Double ended sampling cylinders",
  "Engineered sampling systems & custom gas mixtures",
];

export default function About() {
  return (
    <>
      <PageHero eyebrow="About Manaj" title="The trusted experts in calibration gases & gas-handling solutions">
        Manaj Advanced Materials LLP is a specialty gas and gas-handling solutions company founded by highly experienced industry professionals.
      </PageHero>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20 grid lg:grid-cols-2 gap-14">
        <div className="space-y-5 text-slate-700 leading-relaxed">
          <p className="eyebrow">Business Profile</p>
          <h2 className="text-4xl font-semibold text-[var(--navy)]">Who we are</h2>
          <p>Manaj Advanced Materials LLP was founded with a vision to address the growing market demand for quality products, cost-effective solutions and reliable global supply chains.</p>
          <p>With a focus on technical precision, product reliability and safety, we combine in-house manufacturing capabilities with established manufacturing partnerships to deliver application-specific solutions to customers across diverse industries.</p>
          <p>Our approach is driven by a simple philosophy: <strong className="text-[var(--navy)]">Precision Engineered. Safety Assured.</strong></p>
        </div>
        <div className="bg-white border border-slate-200 p-8">
          <p className="eyebrow">Capabilities</p>
          <ul className="mt-5 divide-y divide-slate-100">
            {CAPS.map((c, i) => (
              <li key={c} className="py-3 flex gap-4 text-slate-700"><span className="font-mono text-xs text-[var(--green)] pt-1">0{i + 1}</span>{c}</li>
            ))}
          </ul>
        </div>
      </section>
      <section className="bg-white border-y border-slate-200 py-20">
        <div className="max-w-7xl mx-auto px-5 lg:px-8 grid md:grid-cols-2 gap-8">
          <div className="border-l-4 border-[var(--navy)] pl-6">
            <p className="eyebrow">Mission</p>
            <p className="mt-3 text-lg text-slate-700">To deliver precision-engineered calibration gas and gas-handling solutions that ensure accuracy, safety and reliability through quality products and dependable global supply.</p>
          </div>
          <div className="border-l-4 border-[var(--green)] pl-6">
            <p className="eyebrow">Vision</p>
            <p className="mt-3 text-lg text-slate-700">To become a globally trusted leader in specialty gases and gas-handling solutions through innovation, technical excellence and uncompromising quality.</p>
          </div>
        </div>
      </section>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20" data-testid="manaj-cergaz-relationship">
        <p className="eyebrow">Manaj & CERGAZ</p>
        <h2 className="mt-3 text-4xl font-semibold text-[var(--navy)]">One company. One specialist brand.</h2>
        <div className="mt-10 grid md:grid-cols-[1fr_auto_1fr] items-center gap-6">
          <div className="bg-white border border-slate-200 p-8 text-center">
            <img src={MANAJ_LOGO} alt="Manaj" className="h-20 mx-auto" />
            <p className="mt-4 text-sm text-slate-600">The company — Manaj Advanced Materials LLP</p>
          </div>
          <span className="font-mono text-xs uppercase tracking-widest text-slate-500 text-center">owns the brand →</span>
          <div className="bg-white border border-slate-200 p-8 text-center">
            <img src={CERGAZ_LOGO} alt="CERGAZ" className="h-12 mx-auto my-4" />
            <p className="mt-4 text-sm text-slate-600">The flagship brand for calibration gas standards and gas-handling products</p>
          </div>
        </div>
        <div className="mt-10 flex flex-wrap gap-4">
          <Link to="/products" className="inline-block bg-[var(--navy)] text-white px-7 py-3 font-semibold hover:bg-[var(--navy-deep)] transition-colors">Explore CERGAZ Products</Link>
          <a href={BROCHURE_URL} target="_blank" rel="noopener noreferrer" className="inline-block border border-[var(--navy)] text-[var(--navy)] px-7 py-3 font-semibold hover:bg-[var(--navy)] hover:text-white transition-colors" data-testid="about-brochure-btn">Download Brochure (PDF)</a>
        </div>
      </section>
    </>
  );
}
