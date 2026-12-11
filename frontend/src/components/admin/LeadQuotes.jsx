import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { FileDown, FilePlus2 } from "lucide-react";
import { toast } from "sonner";
import { API, errMsg } from "@/lib/api";
import { QuoteEditor, inr } from "@/components/admin/QuoteEditor";

export const LeadQuotes = ({ lead, auth }) => {
  const [quotes, setQuotes] = useState([]);
  const [editing, setEditing] = useState(false);

  const load = useCallback(async () => {
    try { setQuotes((await axios.get(`${API}/admin/leads/${lead.id}/quotes`, await auth())).data); } catch (e) { toast.error(errMsg(e)); }
  }, [lead.id, auth]);
  useEffect(() => { load(); setEditing(false); }, [load]);

  const download = async (q) => {
    try {
      const r = await axios.get(`${API}/admin/quotes/${q.id}/pdf`, { ...(await auth()), responseType: "blob" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(r.data);
      a.download = `${q.number.replace(/\//g, "-")}.pdf`;
      a.click();
    } catch (e) { toast.error("Could not download the PDF"); }
  };

  const save = async (body) => {
    try {
      const q = (await axios.post(`${API}/admin/leads/${lead.id}/quotes`, body, await auth())).data;
      toast.success(`Quotation ${q.number} created`);
      setEditing(false);
      load();
      download(q);
    } catch (e) { toast.error(errMsg(e)); }
  };

  return (
    <div data-testid="lead-quotes">
      <div className="flex items-center justify-between mb-2">
        <p className="text-xs font-mono uppercase text-slate-500">Quotations</p>
        {!editing && <button onClick={() => setEditing(true)} className="text-sm text-[var(--navy)] inline-flex items-center gap-1" data-testid="quote-create-btn"><FilePlus2 size={15} />Create Quotation</button>}
      </div>
      {editing && <QuoteEditor lead={lead} onSave={save} onCancel={() => setEditing(false)} />}
      {quotes.length === 0 && !editing && <p className="text-sm text-slate-400">No quotations yet.</p>}
      <div className="space-y-2 mt-2">
        {quotes.map((q) => (
          <div key={q.id} className="flex items-center justify-between border border-slate-200 p-2 text-sm" data-testid={`quote-row-${q.id}`}>
            <span><span className="font-medium">{q.number}</span> · {q.date} · ₹ {inr(q.total)}</span>
            <button onClick={() => download(q)} className="text-[var(--navy)] inline-flex items-center gap-1" data-testid={`quote-download-${q.id}`}><FileDown size={15} />PDF</button>
          </div>
        ))}
      </div>
    </div>
  );
};
