import { useEffect, useState } from "react";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { LeadQuotes } from "@/components/admin/LeadQuotes";

const Row = ({ k, v }) => (
  <div className="grid grid-cols-3 gap-2 py-1.5 border-b border-slate-100 text-sm">
    <span className="font-mono text-xs uppercase text-slate-500">{k}</span><span className="col-span-2 break-words">{v || "—"}</span>
  </div>
);

export const LeadDialog = ({ lead, onClose, onUpdate, auth }) => {
  const [note, setNote] = useState("");
  useEffect(() => { setNote(""); }, [lead?.id]);
  if (!lead) return null;
  return (
    <Dialog open onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto" data-testid="lead-dialog">
        <DialogHeader><DialogTitle className="font-display text-3xl text-[var(--navy)]">{lead.name}</DialogTitle></DialogHeader>
        <div>
          <Row k="Company" v={lead.company} /><Row k="Email" v={lead.email} /><Row k="Phone" v={lead.phone} />
          <Row k="Industry" v={lead.industry} /><Row k="Product" v={lead.product_interest} />
          {lead.gas_mixture && <div className="py-3 text-sm border-b border-slate-100"><p className="font-mono text-xs uppercase text-slate-500 mb-1">Gas mixture</p><p className="whitespace-pre-wrap" data-testid="lead-gas-mixture">{lead.gas_mixture.split(" | ").join("\n")}</p></div>}
          <Row k="Source" v={lead.source} /><Row k="Date" v={new Date(lead.created_at).toLocaleString()} />
          <div className="py-3 text-sm"><p className="font-mono text-xs uppercase text-slate-500 mb-1">Enquiry</p><p className="whitespace-pre-wrap" data-testid="lead-message">{lead.message || "—"}</p></div>
        </div>
        <label className="text-xs font-mono uppercase text-slate-500">Status
          <select className="field mt-1" value={lead.status} onChange={(e) => onUpdate(lead.id, { status: e.target.value })} data-testid="lead-status-select">
            {["New", "Contacted", "Converted", "Closed"].map((s) => <option key={s}>{s}</option>)}
          </select>
        </label>
        <div>
          <p className="text-xs font-mono uppercase text-slate-500 mb-2">Internal notes</p>
          <div className="space-y-2 mb-3" data-testid="lead-notes">
            {lead.notes.map((n, i) => <div key={i} className="bg-slate-50 border border-slate-200 p-2 text-sm"><p>{n.text}</p><p className="text-xs text-slate-400 mt-1">{new Date(n.at).toLocaleString()}</p></div>)}
          </div>
          <textarea className="field" rows={3} value={note} onChange={(e) => setNote(e.target.value)} placeholder="Add an internal note…" data-testid="lead-note-input" />
          <button disabled={!note.trim()} onClick={() => { onUpdate(lead.id, { note }); setNote(""); }} className="mt-2 bg-[var(--navy)] text-white px-5 py-2 text-sm disabled:opacity-50" data-testid="lead-note-save">Add Note</button>
        </div>
        <LeadQuotes lead={lead} auth={auth} />
      </DialogContent>
    </Dialog>
  );
};
