import { useSearchParams } from "react-router-dom";
import { Mail, Phone, MapPin, Globe } from "lucide-react";
import { useSiteContent } from "@/components/site/SiteContentProvider";
import { PageHero } from "@/components/site/PageHero";
import { EnquiryForm } from "@/components/site/EnquiryForm";
import { WaIcon } from "@/components/site/WhatsAppButton";

const MAP_SRC = `https://maps.google.com/maps?q=${encodeURIComponent("Shenolikar Industrial Estate, Bhare, Mulshi, Pune 412115")}&z=14&output=embed`;

export default function Contact() {
  const { CONTACT, whatsappLink } = useSiteContent();
  const [params] = useSearchParams();
  return (
    <>
      <PageHero eyebrow="Contact Manaj" title="Request a quote or technical consultation">
        Tell us about your application and our team will respond with the right CERGAZ solution.
      </PageHero>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-10 lg:py-16 grid lg:grid-cols-3 gap-10">
        <div className="space-y-5 order-2 lg:order-1">
          <h2 className="text-3xl font-semibold text-[var(--navy)]">Manaj Advanced Materials LLP</h2>
          <p className="text-sm text-slate-600">Home of the CERGAZ brand.</p>
          <p className="flex gap-3 text-slate-700" data-testid="contact-address"><MapPin className="text-[var(--green)] shrink-0" size={20} />{CONTACT.address}</p>
          <a href={CONTACT.phoneHref} className="flex gap-3 items-center text-slate-700 hover:text-[var(--navy)]" data-testid="contact-phone"><Phone className="text-[var(--green)]" size={20} />{CONTACT.phone}</a>
          <a href={`mailto:${CONTACT.salesEmail}`} className="flex gap-3 items-center text-slate-700 hover:text-[var(--navy)]" data-testid="contact-sales-email"><Mail className="text-[var(--green)]" size={20} />{CONTACT.salesEmail}</a>
          <a href={`mailto:${CONTACT.email}`} className="flex gap-3 items-center text-slate-700 hover:text-[var(--navy)]" data-testid="contact-email"><Mail className="text-[var(--green)]" size={20} />{CONTACT.email}</a>
          <a href={`https://${CONTACT.website}`} target="_blank" rel="noopener noreferrer" className="flex gap-3 items-center text-slate-700 hover:text-[var(--navy)]" data-testid="contact-website"><Globe className="text-[var(--green)]" size={20} />{CONTACT.website}</a>
          <a href={whatsappLink()} target="_blank" rel="noopener noreferrer" data-testid="contact-whatsapp"
            className="inline-flex items-center gap-2 bg-[#25D366] hover:bg-[#1fb857] text-white font-semibold px-5 py-3 transition-colors">
            <WaIcon /> Chat on WhatsApp
          </a>
        </div>
        <div className="order-1 lg:order-2 lg:col-span-2">
          <EnquiryForm defaultProduct={params.get("product") || ""} />
        </div>
      </section>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 pb-20">
        <div className="border border-slate-200 bg-white p-2">
          <iframe title="Manaj Advanced Materials location" src={MAP_SRC} className="w-full h-[380px] border-0" loading="lazy" referrerPolicy="no-referrer-when-downgrade" data-testid="contact-map" />
        </div>
      </section>
    </>
  );
}
