import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { Menu, X } from "lucide-react";
import { MANAJ_LOGO } from "@/data/site";

const NAV = [
  ["/", "Home"], ["/about", "About Manaj"], ["/products", "CERGAZ Products"],
  ["/industries", "Industries"], ["/quality", "Quality & Safety"], ["/contact", "Contact"],
];

export const Header = () => {
  const [open, setOpen] = useState(false);
  const cls = ({ isActive }) =>
    `text-sm font-medium transition-colors hover:text-[var(--navy)] ${isActive ? "text-[var(--navy)]" : "text-slate-600"}`;
  return (
    <header className="sticky top-0 z-40 bg-white/90 backdrop-blur-md border-b border-slate-200" data-testid="site-header">
      <div className="max-w-7xl mx-auto px-5 lg:px-8 h-20 flex items-center justify-between">
        <Link to="/" data-testid="header-logo-link"><img src={MANAJ_LOGO} alt="Manaj Advanced Materials LLP" className="h-14 w-auto" /></Link>
        <nav className="hidden lg:flex items-center gap-7">
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end className={cls} data-testid={`nav-${label.toLowerCase().replace(/[^a-z]+/g, "-")}`}>{label}</NavLink>
          ))}
          <Link to="/contact" data-testid="header-quote-btn" className="bg-[var(--green)] hover:bg-[#4b9a39] text-white text-sm font-semibold px-5 py-2.5 transition-colors">Request a Quote</Link>
        </nav>
        <button className="lg:hidden p-2" onClick={() => setOpen(!open)} data-testid="mobile-menu-toggle" aria-label="Menu">
          {open ? <X /> : <Menu />}
        </button>
      </div>
      {open && (
        <nav className="lg:hidden border-t border-slate-200 bg-white px-5 py-4 flex flex-col gap-4" data-testid="mobile-menu">
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end className={cls} onClick={() => setOpen(false)}>{label}</NavLink>
          ))}
          <Link to="/contact" onClick={() => setOpen(false)} className="bg-[var(--green)] text-white text-sm font-semibold px-5 py-3 text-center">Request a Quote</Link>
        </nav>
      )}
    </header>
  );
};
