import { useSearchParams } from "react-router-dom";
import { Mail, Phone, MapPin } from "lucide-react";
import { CONTACT } from "@/data/site";
import { PageHero } from "@/components/site/PageHero";
import { EnquiryForm } from "@/components/site/EnquiryForm";

export default function Contact() {
  const [params] = useSearchParams();
  return (
    <>
      <PageHero eyebrow="Contact Manaj" title="Request a quote or technical consultation">
        Tell us about your application and our team will respond with the right CERGAZ solution.
      </PageHero>
      <section className="max-w-7xl mx-auto px-5 lg:px-8 py-20 grid lg:grid-cols-3 gap-10">
        <div className="space-y-6">
          <h2 className="text-3xl font-semibold text-[var(--navy)]">Manaj Advanced Materials LLP</h2>
          <p className="text-sm text-slate-600">Home of the CERGAZ brand.</p>
          <a href={`mailto:${CONTACT.email}`} className="flex gap-3 items-center text-slate-700 hover:text-[var(--navy)]" data-testid="contact-email"><Mail className="text-[var(--green)]" size={20} />{CONTACT.email}</a>
          {CONTACT.phone && <p className="flex gap-3 items-center text-slate-700"><Phone className="text-[var(--green)]" size={20} />{CONTACT.phone}</p>}
          {CONTACT.address && <p className="flex gap-3 text-slate-700"><MapPin className="text-[var(--green)] shrink-0" size={20} />{CONTACT.address}</p>}
        </div>
        <div className="lg:col-span-2">
          <EnquiryForm defaultProduct={params.get("product") || ""} />
        </div>
      </section>
    </>
  );
}
