import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { Menu, X } from "lucide-react";
import { useSiteContent } from "@/components/site/SiteContentProvider";

const NAV = [
  ["/", "Home"], ["/about", "About Manaj"], ["/products", "CERGAZ Products"],
  ["/industries", "Industries"], ["/quality", "Quality & Safety"], ["/contact", "Contact"],
];

export const Header = () => {
  const { MANAJ_LOGO } = useSiteContent();
  const [open, setOpen] = useState(false);
  const cls = ({ isActive }) =>
    `site-nav-link ${isActive ? "is-active" : ""}`;
  return (
    <header className="sticky top-0 z-40 bg-white border-b border-slate-200" data-testid="site-header">
      <div className="max-w-7xl mx-auto px-5 lg:px-8 h-20 flex items-center justify-between gap-4">
        <Link to="/" data-testid="header-logo-link" onClick={() => setOpen(false)}><img src={MANAJ_LOGO} alt="Manaj Advanced Materials LLP" className="site-logo" /></Link>
        <nav aria-label="Main navigation" className="hidden lg:flex items-center gap-4 xl:gap-7">
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end className={cls} data-testid={`nav-${label.toLowerCase().replace(/[^a-z]+/g, "-")}`}>{label}</NavLink>
          ))}
          <Link to="/contact" data-testid="header-quote-btn" className="button-primary">Request a Quote</Link>
        </nav>
        <button className="lg:hidden p-2 text-[var(--navy)]" onClick={() => setOpen(!open)} data-testid="mobile-menu-toggle" aria-label="Menu" aria-expanded={open} aria-controls="mobile-navigation">
          {open ? <X /> : <Menu />}
        </button>
      </div>
      {open && (
        <nav id="mobile-navigation" aria-label="Mobile navigation" className="lg:hidden border-t border-slate-200 bg-white px-5 py-4 flex flex-col gap-4" data-testid="mobile-menu">
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end className={cls} onClick={() => setOpen(false)}>{label}</NavLink>
          ))}
          <Link to="/contact" onClick={() => setOpen(false)} className="button-primary justify-center">Request a Quote</Link>
        </nav>
      )}
    </header>
  );
};
