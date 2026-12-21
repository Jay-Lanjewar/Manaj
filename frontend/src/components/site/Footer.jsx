import { Link } from "react-router-dom";
import { Mail, Phone, MapPin } from "lucide-react";
import { TAGLINE } from "@/data/site";
import { useSiteContent } from "@/components/site/SiteContentProvider";

export const Footer = () => {
  const { CONTACT, PRODUCTS } = useSiteContent();
  return (
  <footer className="bg-[var(--navy-deep)] text-slate-300" data-testid="site-footer">
    <div className="max-w-7xl mx-auto px-5 lg:px-8 py-16 grid gap-10 md:grid-cols-4">
      <div className="md:col-span-2">
        <h3 className="text-white text-3xl font-semibold">Manaj Advanced Materials LLP</h3>
        <p className="mt-2 text-[var(--green)] font-mono text-xs uppercase tracking-[0.2em]">{TAGLINE}</p>
        <p className="mt-5 text-sm max-w-md leading-relaxed text-slate-400">
          Specialty gas and gas-handling solutions company. CERGAZ is a brand of Manaj Advanced Materials LLP.
        </p>
      </div>
      <div>
        <p className="eyebrow mb-4">CERGAZ Range</p>
        <ul className="space-y-2 text-sm">
          {PRODUCTS.slice(0, 6).map((p) => (
            <li key={p.slug}><a href={`/products#${p.slug}`} className="hover:text-white transition-colors">{p.name}</a></li>
          ))}
        </ul>
      </div>
      <div>
        <p className="eyebrow mb-4">Contact</p>
        <ul className="space-y-3 text-sm">
          <li className="flex gap-2"><Mail size={16} className="mt-0.5 text-[var(--green)]" /><span><a href={`mailto:${CONTACT.salesEmail}`} data-testid="footer-sales-email">{CONTACT.salesEmail}</a> / <a href={`mailto:${CONTACT.email}`} data-testid="footer-email">{CONTACT.email}</a></span></li>
          {CONTACT.phone && <li className="flex gap-2"><Phone size={16} className="mt-0.5 text-[var(--green)]" /><a href={CONTACT.phoneHref} data-testid="footer-phone">{CONTACT.phone}</a></li>}
          {CONTACT.address && <li className="flex gap-2"><MapPin size={16} className="mt-0.5 text-[var(--green)] shrink-0" /><span data-testid="footer-address">{CONTACT.address}</span></li>}
        </ul>
        <Link to="/contact" className="inline-block mt-6 border border-[var(--green)] text-white text-sm px-4 py-2 hover:bg-[var(--green)] transition-colors">Send an Enquiry</Link>
      </div>
    </div>
    <div className="border-t border-white/10">
      <div className="max-w-7xl mx-auto px-5 lg:px-8 py-5 flex flex-col sm:flex-row justify-between gap-2 text-xs text-slate-500">
        <span>© {new Date().getFullYear()} Manaj Advanced Materials LLP. CERGAZ is a brand of Manaj Advanced Materials LLP.</span>
        <Link to="/admin" className="hover:text-slate-300" data-testid="footer-owner-login">Owner Login</Link>
      </div>
    </div>
  </footer>
  );
};
