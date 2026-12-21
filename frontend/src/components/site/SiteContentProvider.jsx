import { createContext, useContext, useEffect, useMemo, useState } from "react";
import * as site from "@/data/site";
import { API } from "@/lib/api";

const fallback = {
  home: {
    heading: "Manaj Advanced Materials LLP",
    description: "A specialty gas and gas-handling solutions company — and the company behind CERGAZ, our specialist brand for calibration gas standards and gas-handling equipment.",
    promotionHeading: "Need a custom calibration gas mixture?",
    promotionDescription: "Share your application, components and concentrations — our team will respond with a solution.",
    actionLabel: "Request a Quote",
  },
  company: {
    heading: "Who we are",
    description: "Manaj Advanced Materials LLP was founded with a vision to address the growing market demand for quality products, cost-effective solutions and reliable global supply chains.",
    approach: "With a focus on technical precision, product reliability and safety, we combine in-house manufacturing capabilities with established manufacturing partnerships to deliver application-specific solutions across diverse industries.",
    mission: "To deliver precision-engineered calibration gas and gas-handling solutions that ensure accuracy, safety and reliability through quality products and dependable global supply.",
    vision: "To become a globally trusted leader in specialty gases and gas-handling solutions through innovation, technical excellence and uncompromising quality.",
  },
  contact: site.CONTACT,
  branding: { manajLogo: site.MANAJ_LOGO, cergazLogo: site.CERGAZ_LOGO, brochure: site.BROCHURE_URL },
  products: site.PRODUCTS,
};

const Context = createContext(fallback);

export function SiteContentProvider({ children }) {
  const [content, setContent] = useState(null);
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 5000);
    fetch(`${API}/content/public`, { signal: controller.signal })
      .then(r => { if (!r.ok) throw new Error("Content unavailable"); return r.json(); })
      .then(data => {
        if (!active) return;
        setContent(data);
        try { localStorage.setItem("manaj-published-content", JSON.stringify(data)); } catch {}
      })
      .catch(() => {
        if (!active) return;
        let cached;
        try { cached = JSON.parse(localStorage.getItem("manaj-published-content")); } catch {}
        setContent(cached || fallback);
      })
      .finally(() => clearTimeout(timeout));
    return () => { active = false; controller.abort(); clearTimeout(timeout); };
  }, []);
  if (!content) return <div role="status" className="p-6 text-slate-600">Loading website…</div>;
  return <Context.Provider value={content}>{children}</Context.Provider>;
}

export function useSiteContent() {
  const content = useContext(Context);
  return useMemo(() => ({
    ...content,
    PRODUCTS: content.products,
    PRODUCT_NAMES: [...content.products.map(p => p.name), "Custom Gas Mixtures", "Other / Not sure"],
    GAS_PRODUCTS: [...content.products.filter(p => p.category === "Calibration Gases").map(p => p.name), "Custom Gas Mixtures"],
    CONTACT: content.contact,
    MANAJ_LOGO: content.branding.manajLogo,
    CERGAZ_LOGO: content.branding.cergazLogo,
    BROCHURE_URL: content.branding.brochure,
    whatsappLink: (text = "Hello Manaj, I have an enquiry about CERGAZ products.") =>
      `https://wa.me/${content.contact.whatsapp}?text=${encodeURIComponent(text)}`,
  }), [content]);
}
