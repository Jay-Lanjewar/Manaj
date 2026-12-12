import { useState } from "react";
import { Plus, Trash2, Loader2 } from "lucide-react";

const inr = (n) => Number(n || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const DEFAULT_TERMS = {
  gst_percent: 18, gst_mode: "CGST+SGST", validity_days: 30,
  payment_terms: "100% advance against proforma invoice",
  delivery_terms: "Ex-works Pune. Delivery within 2–3 weeks from receipt of confirmed PO and payment.",
  reference: "", gstin: "", notes: "",
};
const firstItem = (lead) => ({
  description: [lead.product_interest, lead.gas_mixture].filter(Boolean).join(" — ") || "", hsn: "", qty: 1, unit: "Nos", rate: 0,
});

const ItemRow = ({ it, i, set, remove }) => (
  <div className="grid grid-cols-12 gap-2" data-testid={`quote-item-${i}`}>
    <textarea rows={2} className="field col-span-12 sm:col-span-5" placeholder="Description" value={it.description} onChange={(e) => set(i, { description: e.target.value })} data-testid={`quote-item-desc-${i}`} />
    <input className="field col-span-4 sm:col-span-2" placeholder="HSN" value={it.hsn} onChange={(e) => set(i, { hsn: e.target.value })} data-testid={`quote-item-hsn-${i}`} />
    <input className="field col-span-3 sm:col-span-1 !px-2" type="number" min="0" step="any" value={it.qty} onChange={(e) => set(i, { qty: e.target.value })} data-testid={`quote-item-qty-${i}`} />
    <input className="field col-span-5 sm:col-span-1 !px-2" placeholder="Unit" value={it.unit} onChange={(e) => set(i, { unit: e.target.value })} data-testid={`quote-item-unit-${i}`} />
    <input className="field col-span-12 sm:col-span-2" type="number" min="0" step="any" placeholder="Rate (₹)" value={it.rate} onChange={(e) => set(i, { rate: e.target.value })} data-testid={`quote-item-rate-${i}`} />
    <button type="button" onClick={() => remove(i)} className="col-span-12 sm:col-span-1 text-slate-400 hover:text-red-600 flex justify-center items-center" aria-label="Remove item" data-testid={`quote-item-remove-${i}`}><Trash2 size={16} /></button>
  </div>
);

export const QuoteEditor = ({ lead, onSave, onCancel }) => {
  const [items, setItems] = useState([firstItem(lead)]);
  const [t, setT] = useState(DEFAULT_TERMS);
  const [busy, setBusy] = useState(false);
  const set = (i, patch) => setItems(items.map((it, j) => (j === i ? { ...it, ...patch } : it)));
  const remove = (i) => setItems(items.length > 1 ? items.filter((_, j) => j !== i) : items);
  const subtotal = items.reduce((s, it) => s + Number(it.qty || 0) * Number(it.rate || 0), 0);
  const gst = (subtotal * Number(t.gst_percent || 0)) / 100;
  const valid = items.every((it) => it.description.trim() && Number(it.qty) > 0 && Number(it.rate) >= 0);
  const f = (k) => (e) => setT({ ...t, [k]: e.target.value });

  const save = async () => {
    setBusy(true);
    await onSave({ ...t, gst_percent: Number(t.gst_percent), validity_days: Number(t.validity_days),
      items: items.map((it) => ({ ...it, qty: Number(it.qty), rate: Number(it.rate) })) });
    setBusy(false);
  };

  return (
    <div className="border border-slate-200 bg-slate-50 p-4 space-y-3" data-testid="quote-editor">
      <p className="text-xs font-mono uppercase text-[var(--navy)]">New quotation · prices in ₹ (INR)</p>
      <div className="hidden sm:grid grid-cols-12 gap-2 text-[10px] font-mono uppercase text-slate-500">
        <span className="col-span-5">Description</span><span className="col-span-2">HSN/SAC</span><span>Qty</span><span>Unit</span><span className="col-span-2">Rate (₹)</span>
      </div>
      {items.map((it, i) => <ItemRow key={i} it={it} i={i} set={set} remove={remove} />)}
      <button type="button" onClick={() => setItems([...items, { description: "", hsn: "", qty: 1, unit: "Nos", rate: 0 }])} className="text-sm text-[var(--navy)] inline-flex items-center gap-1" data-testid="quote-add-item"><Plus size={14} />Add item</button>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
        <label className="text-xs text-slate-500">GST %<input className="field mt-1" type="number" min="0" max="28" value={t.gst_percent} onChange={f("gst_percent")} data-testid="quote-gst-percent" /></label>
        <label className="text-xs text-slate-500">GST type<select className="field mt-1" value={t.gst_mode} onChange={f("gst_mode")} data-testid="quote-gst-mode"><option>CGST+SGST</option><option>IGST</option></select></label>
        <label className="text-xs text-slate-500">Valid (days)<input className="field mt-1" type="number" min="1" value={t.validity_days} onChange={f("validity_days")} data-testid="quote-validity" /></label>
        <label className="text-xs text-slate-500">Your GSTIN<input className="field mt-1" value={t.gstin} onChange={f("gstin")} placeholder="Optional" data-testid="quote-gstin" /></label>
      </div>
      <input className="field" placeholder="Customer reference (optional)" value={t.reference} onChange={f("reference")} data-testid="quote-reference" />
      <textarea className="field" rows={2} value={t.payment_terms} onChange={f("payment_terms")} placeholder="Payment terms" data-testid="quote-payment-terms" />
      <textarea className="field" rows={2} value={t.delivery_terms} onChange={f("delivery_terms")} placeholder="Delivery terms" data-testid="quote-delivery-terms" />
      <textarea className="field" rows={2} value={t.notes} onChange={f("notes")} placeholder="Notes (optional)" data-testid="quote-notes" />
      <div className="text-sm text-right space-y-0.5" data-testid="quote-totals">
        <p>Sub-total: ₹ {inr(subtotal)}</p><p>GST: ₹ {inr(gst)}</p>
        <p className="font-semibold text-[var(--navy)]" data-testid="quote-grand-total">Grand total: ₹ {inr(subtotal + gst)}</p>
      </div>
      <div className="flex gap-2 justify-end">
        <button type="button" onClick={onCancel} className="px-4 py-2 text-sm border border-slate-300" data-testid="quote-cancel">Cancel</button>
        <button type="button" disabled={!valid || busy} onClick={save} className="px-5 py-2 text-sm bg-[var(--green)] text-white disabled:opacity-50 inline-flex items-center gap-2" data-testid="quote-save">
          {busy && <Loader2 size={14} className="animate-spin" />}Save & Download PDF
        </button>
      </div>
    </div>
  );
};

export { inr };
