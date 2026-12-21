import { useCallback, useEffect, useState } from "react";
import { Link, Navigate, useSearchParams } from "react-router-dom";
import axios from "axios";
import { Show, UserButton, useAuth } from "@clerk/react";
import { Download, Search } from "lucide-react";
import { toast } from "sonner";
import { API, errMsg } from "@/lib/api";
import { MANAJ_LOGO } from "@/data/site";
import { LeadDialog } from "@/components/admin/LeadDialog";
import { ContentManager } from "@/components/admin/ContentManager";
import { NotificationManager } from "@/components/admin/NotificationManager";

const STATUS_COLORS = { New: "bg-blue-100 text-blue-800", Contacted: "bg-amber-100 text-amber-800", Converted: "bg-green-100 text-green-800", Closed: "bg-slate-200 text-slate-700" };
export const StatusBadge = ({ s }) => <span className={`text-xs px-2 py-0.5 font-medium ${STATUS_COLORS[s]}`}>{s}</span>;

const Stat = ({ label, value, id }) => (
  <div className="bg-white border border-slate-200 p-5" data-testid={`stat-${id}`}>
    <p className="text-xs font-mono uppercase text-slate-500">{label}</p>
    <p className="mt-2 font-display text-4xl font-semibold text-[var(--navy)]">{value ?? "–"}</p>
  </div>
);

const Dashboard = () => {
  const { getToken } = useAuth();
  const [role, setRole] = useState(null);
  const [data, setData] = useState({ leads: [], stats: {} });
  const [filters, setFilters] = useState({ q: "", status: "", source: "" });
  const [selected, setSelected] = useState(null);
  const [portalTab, setPortalTab] = useState("Enquiries");
  const [params] = useSearchParams();
  const linkedLead = params.get("lead");

  const auth = useCallback(async () => ({ headers: { Authorization: `Bearer ${await getToken()}` } }), [getToken]);

  const load = useCallback(async () => {
    try {
      const r = await axios.get(`${API}/admin/leads`, { ...(await auth()), params: filters });
      setData(r.data);
    } catch (e) { toast.error(errMsg(e)); }
  }, [auth, filters]);

  useEffect(() => { (async () => {
    try { setRole((await axios.get(`${API}/me`, await auth())).data.role); } catch { setRole("error"); }
  })(); }, [auth]);
  useEffect(() => { if (role === "admin") load(); }, [role, load]);
  useEffect(() => {
    if (role !== "admin" || !linkedLead) return;
    let active = true;
    (async () => {
      try {
        const r = await axios.get(`${API}/admin/leads/${encodeURIComponent(linkedLead)}`, await auth());
        if (active) { setSelected(r.data); setPortalTab("Enquiries"); }
      } catch (e) { if (active) toast.error(errMsg(e)); }
    })();
    return () => { active = false; };
  }, [role, linkedLead, auth]);

  const exportCsv = async () => {
    const r = await axios.get(`${API}/admin/leads/export`, { ...(await auth()), params: filters, responseType: "blob" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(r.data);
    a.download = `manaj-leads-${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
  };

  const update = async (id, body) => {
    try {
      const r = await axios.patch(`${API}/admin/leads/${id}`, body, await auth());
      setSelected(r.data);
      toast.success("Lead updated");
      load();
    } catch (e) { toast.error(errMsg(e)); }
  };

  if (role === null) return <p className="p-10 text-slate-500">Loading…</p>;
  if (role !== "admin") return (
    <div className="p-10 max-w-lg" data-testid="admin-access-denied">
      <h2 className="text-3xl font-semibold text-[var(--navy)]">Access restricted</h2>
      <p className="mt-2 text-slate-600">This dashboard is only available to Manaj administrators.</p>
      <Link to="/" className="mt-4 inline-block underline text-[var(--navy)]">Back to website</Link>
    </div>
  );

  const s = data.stats;
  const setF = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });
  return (
    <div className="max-w-7xl mx-auto px-5 lg:px-8 py-8" data-testid="admin-dashboard">
      <nav aria-label="Company portal" className="flex flex-wrap gap-2 mb-8">
        {["Enquiries", "Website", "Notifications"].map(t => <button key={t} onClick={() => setPortalTab(t)}
          className={`px-4 py-2 text-sm ${portalTab === t ? "bg-[var(--navy)] text-white" : "bg-white border" }`}>{t}</button>)}
      </nav>
      {portalTab === "Website" ? <ContentManager auth={auth} /> :
       portalTab === "Notifications" ? <NotificationManager auth={auth} /> : <>
      <h1 className="text-4xl font-semibold text-[var(--navy)]">Leads</h1>
      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        <Stat label="Total" value={s.total} id="total" /><Stat label="New" value={s.new} id="new" />
        <Stat label="Contacted" value={s.contacted} id="contacted" /><Stat label="Converted" value={s.converted} id="converted" />
      </div>
      <div className="mt-6 flex flex-col md:flex-row gap-3">
        <div className="relative flex-1"><Search size={16} className="absolute left-3 top-3 text-slate-400" />
          <input className="field pl-9" placeholder="Search name, company, email, product…" value={filters.q} onChange={setF("q")} data-testid="admin-search" /></div>
        <select className="field md:w-44" value={filters.status} onChange={setF("status")} data-testid="admin-filter-status">
          <option value="">All statuses</option>{["New", "Contacted", "Converted", "Closed"].map((x) => <option key={x}>{x}</option>)}
        </select>
        <select className="field md:w-44" value={filters.source} onChange={setF("source")} data-testid="admin-filter-source">
          <option value="">All sources</option><option>Website</option><option>Chatbot</option>
        </select>
        <button onClick={exportCsv} className="bg-[var(--navy)] text-white px-5 py-2.5 text-sm inline-flex items-center gap-2" data-testid="admin-export-csv"><Download size={16} />Export CSV</button>
      </div>
      <div className="mt-6 bg-white border border-slate-200 overflow-x-auto">
        <table className="w-full text-sm min-w-[900px]" data-testid="leads-table">
          <thead className="bg-slate-50 text-left text-xs font-mono uppercase text-slate-500">
            <tr>{["Date", "Name", "Company", "Contact", "Industry", "Product", "Source", "Status"].map((h) => <th key={h} className="px-4 py-3">{h}</th>)}</tr>
          </thead>
          <tbody>
            {data.leads.length === 0 && <tr><td colSpan={8} className="px-4 py-10 text-center text-slate-500" data-testid="leads-empty">No enquiries yet.</td></tr>}
            {data.leads.map((l) => (
              <tr key={l.id} onClick={() => setSelected(l)} className="border-t border-slate-100 hover:bg-slate-50 cursor-pointer" data-testid={`lead-row-${l.id}`}>
                <td className="px-4 py-3 whitespace-nowrap">{new Date(l.created_at).toLocaleDateString()}</td>
                <td className="px-4 py-3 font-medium">{l.name}</td>
                <td className="px-4 py-3">{l.company}</td>
                <td className="px-4 py-3">{l.email}<br /><span className="text-slate-500">{l.phone}</span></td>
                <td className="px-4 py-3">{l.industry}</td>
                <td className="px-4 py-3">{l.product_interest}</td>
                <td className="px-4 py-3">{l.source}</td>
                <td className="px-4 py-3"><StatusBadge s={l.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <LeadDialog lead={selected} onClose={() => setSelected(null)} onUpdate={update} auth={auth} />
      </>}
    </div>
  );
};

export default function Admin() {
  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-5 lg:px-8 h-16 flex items-center justify-between">
          <Link to="/"><img src={MANAJ_LOGO} alt="Manaj" className="h-11" /></Link>
          <div className="flex items-center gap-4"><span className="text-xs font-mono uppercase text-slate-500 hidden sm:inline">Owner Dashboard</span><UserButton /></div>
        </div>
      </header>
      <Show when="signed-in"><Dashboard /></Show>
      <Show when="signed-out"><Navigate to="/sign-in" replace /></Show>
    </div>
  );
}
