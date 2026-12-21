import { useCallback, useState } from "react";
import { CheckCircle2, Loader2 } from "lucide-react";
import { INDUSTRIES } from "@/data/site";
import { useSiteContent } from "@/components/site/SiteContentProvider";
import { submitLead, errMsg } from "@/lib/api";
import { GasMixBuilder } from "@/components/site/GasMixBuilder";

const EMPTY = { name: "", company: "", email: "", phone: "", industry: "", product_interest: "", message: "", website: "" };

const Field = ({ label, children }) => (
  <label className="block">
    <span className="block text-xs font-mono uppercase tracking-wider text-slate-500 mb-1.5">{label}</span>
    {children}
  </label>
);

export const EnquiryForm = ({ defaultProduct = "" }) => {
  const { PRODUCT_NAMES, GAS_PRODUCTS } = useSiteContent();
  const [f, setF] = useState({ ...EMPTY, product_interest: defaultProduct });
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");
  const [gasMix, setGasMix] = useState("");
  const [resetKey, setResetKey] = useState(0);
  const onGasChange = useCallback((v) => setGasMix(v), []);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const showBuilder = !f.product_interest || GAS_PRODUCTS.includes(f.product_interest);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await submitLead({ ...f, gas_mixture: showBuilder ? gasMix : "", source: "Website" });
      setDone(true);
      setF(EMPTY);
      setResetKey((k) => k + 1);
    } catch (err) {
      setError(errMsg(err));
    } finally {
      setBusy(false);
    }
  };

  if (done) return (
    <div className="bg-white border border-slate-200 p-10 text-center" data-testid="enquiry-success">
      <CheckCircle2 className="mx-auto text-[var(--green)]" size={48} />
      <h3 className="mt-4 text-3xl font-semibold text-[var(--navy)]">Thank you for your enquiry</h3>
      <p className="mt-2 text-slate-600">Our team at Manaj Advanced Materials will get back to you shortly.</p>
      <button onClick={() => setDone(false)} className="mt-6 text-sm text-[var(--navy)] underline" data-testid="enquiry-new-btn">Send another enquiry</button>
    </div>
  );

  return (
    <form onSubmit={submit} className="bg-white border border-slate-200 p-6 sm:p-8 grid gap-5 sm:grid-cols-2" data-testid="enquiry-form">
      <Field label="Full name *"><input required minLength={2} className="field" value={f.name} onChange={set("name")} data-testid="enquiry-name" /></Field>
      <Field label="Company"><input className="field" value={f.company} onChange={set("company")} data-testid="enquiry-company" /></Field>
      <Field label="Email *"><input required type="email" className="field" value={f.email} onChange={set("email")} data-testid="enquiry-email" /></Field>
      <Field label="Phone"><input className="field" pattern="[0-9+()\-\s]{7,20}" title="7–20 digits" value={f.phone} onChange={set("phone")} data-testid="enquiry-phone" /></Field>
      <Field label="Industry">
        <select className="field" value={f.industry} onChange={set("industry")} data-testid="enquiry-industry">
          <option value="">Select industry</option>
          {INDUSTRIES.map((i) => <option key={i}>{i}</option>)}
          <option>Other</option>
        </select>
      </Field>
      <Field label="Product interest">
        <select className="field" value={f.product_interest} onChange={set("product_interest")} data-testid="enquiry-product">
          <option value="">Select product</option>
          {PRODUCT_NAMES.map((p) => <option key={p}>{p}</option>)}
        </select>
      </Field>
      {showBuilder && <div className="sm:col-span-2"><GasMixBuilder onChange={onGasChange} resetKey={resetKey} /></div>}
      <div className="sm:col-span-2">
        <Field label="Enquiry details *"><textarea required minLength={5} rows={5} className="field" value={f.message} onChange={set("message")} placeholder="Gas mixture, concentration, cylinder size, quantity, application…" data-testid="enquiry-message" /></Field>
      </div>
      <input type="text" tabIndex={-1} autoComplete="off" value={f.website} onChange={set("website")} className="hidden" aria-hidden="true" />
      {error && <p className="sm:col-span-2 text-sm text-red-600" data-testid="enquiry-error">{error}</p>}
      <div className="sm:col-span-2">
        <button disabled={busy} className="bg-[var(--navy)] hover:bg-[var(--navy-deep)] text-white font-semibold px-8 py-3 inline-flex items-center gap-2 transition-colors disabled:opacity-60" data-testid="enquiry-submit">
          {busy && <Loader2 size={16} className="animate-spin" />} Submit Enquiry
        </button>
      </div>
    </form>
  );
};
