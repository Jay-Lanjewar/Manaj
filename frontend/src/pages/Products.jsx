import { useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import { Check, Download } from "lucide-react";
import { useSiteContent } from "@/components/site/SiteContentProvider";
import { PageHero } from "@/components/site/PageHero";

const Specs = ({ p }) => (
  <>
    {p.specs.length > 0 && (
      <table className="w-full text-sm mt-6 border border-slate-200">
        <tbody>
          {p.specs.map(([k, v]) => (
            <tr key={k} className="border-b border-slate-100 last:border-0">
              <td className="py-2 px-3 font-mono text-xs uppercase text-slate-500 w-2/5 bg-slate-50">{k}</td>
              <td className="py-2 px-3 text-slate-800">{v}</td>
            </tr>
          ))}
        </tbody>
      </table>
    )}
    {p.table && (
      <div className="overflow-x-auto mt-6">
        <table className="w-full text-sm border border-slate-200 min-w-[480px]">
          <thead className="bg-[var(--navy)] text-white"><tr>{p.table.head.map((h) => <th key={h} className="py-2 px-3 text-left font-medium">{h}</th>)}</tr></thead>
          <tbody>{p.table.rows.map((r) => <tr key={r[0]} className="border-b border-slate-100">{r.map((c, i) => <td key={i} className="py-2 px-3">{c}</td>)}</tr>)}</tbody>
        </table>
      </div>
    )}
    {p.note && <p className="mt-3 text-xs text-slate-500">{p.note}</p>}
  </>
);

const ProductBlock = ({ p, i }) => (
  <article id={p.slug} className="scroll-mt-24 grid lg:grid-cols-2 gap-10 py-16 border-b border-slate-200" data-testid={`product-${p.slug}`}>
    <div className={`min-w-0 ${i % 2 ? "lg:order-2" : ""}`}>
      <div className="catalog-image grid gap-3" style={{ gridTemplateColumns: p.image2 ? "2fr 1fr" : "1fr" }}>
        {p.image ? <img src={p.image} alt={p.name} loading="lazy" className="w-full aspect-[4/3] object-contain" />
          : <div className="aspect-[4/3] flex items-center justify-center text-sm text-slate-500">Image unavailable</div>}
        {p.image2 && <img src={p.image2} alt={`${p.name} variant`} loading="lazy" className="w-full aspect-[4/3] object-contain self-center" />}
      </div>
    </div>
    <div className="min-w-0">
      <p className="font-mono text-xs text-[var(--green)]">0{i + 1} — {p.category}</p>
      <h2 className="mt-2 text-4xl font-semibold text-[var(--navy)]">{p.name}</h2>
      <p className="mt-4 text-slate-700 leading-relaxed">{p.summary}</p>
      <ul className="mt-6 space-y-2">
        {p.features.map((f) => <li key={f} className="flex gap-2 text-sm text-slate-700"><Check size={16} className="text-[var(--green)] mt-0.5 shrink-0" />{f}</li>)}
      </ul>
      <Specs p={p} />
      <Link to={`/contact?product=${encodeURIComponent(p.name)}`} className="mt-8 inline-block bg-[var(--green)] hover:bg-[#4b9a39] text-white font-semibold px-7 py-3 transition-colors" data-testid={`enquire-${p.slug}`}>Enquire Now</Link>
    </div>
  </article>
);

export default function Products() {
  const { BROCHURE_URL, CERGAZ_LOGO, PRODUCTS } = useSiteContent();
  const { hash } = useLocation();
  useEffect(() => {
    if (hash) setTimeout(() => document.getElementById(hash.slice(1))?.scrollIntoView(), 100);
  }, [hash]);
  return (
    <>
      <PageHero eyebrow="CERGAZ — A brand of Manaj Advanced Materials LLP" title="Calibration Gas & Gas-Handling Solutions">
        <img src={CERGAZ_LOGO} alt="CERGAZ" className="h-10 bg-white px-3 py-1 mb-5" />
        Calibration gas standards and a comprehensive range of gas-handling products — cylinders, regulators and sampling cylinders.
        <div className="mt-8">
          <a href={BROCHURE_URL} target="_blank" rel="noopener noreferrer" data-testid="brochure-download-btn"
            className="inline-flex items-center gap-2 bg-[var(--green)] hover:bg-[#4b9a39] text-white font-semibold px-6 py-3 transition-colors">
            <Download size={18} /> Download CERGAZ Brochure (PDF)
          </a>
        </div>
      </PageHero>
      <nav className="sticky top-20 z-30 bg-white border-b border-slate-200 overflow-x-auto">
        <div className="max-w-7xl mx-auto px-5 lg:px-8 flex gap-6 text-xs font-mono uppercase whitespace-nowrap py-3">
          {PRODUCTS.map((p) => <a key={p.slug} href={`#${p.slug}`} className="text-slate-500 hover:text-[var(--navy)]">{p.name}</a>)}
        </div>
      </nav>
      <section className="max-w-7xl mx-auto px-5 lg:px-8">
        {PRODUCTS.map((p, i) => <ProductBlock key={p.slug} p={p} i={i} />)}
        <p className="py-10 text-sm text-slate-600">Typical regulator applications: calibration gas delivery, gas detector calibration, pump-based instruments, handheld gas detectors, analytical and laboratory systems.</p>
      </section>
    </>
  );
}
