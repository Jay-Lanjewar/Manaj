import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { toast } from "sonner";
import { API, errMsg } from "@/lib/api";

export function NotificationManager({ auth }) {
  const [items, setItems] = useState(null);
  const load = useCallback(async () => {
    try { setItems((await axios.get(`${API}/admin/notifications`, await auth())).data); }
    catch (e) { toast.error(errMsg(e)); setItems([]); }
  }, [auth]);
  useEffect(() => { load(); }, [load]);
  const retry = async id => {
    try { await axios.post(`${API}/admin/notifications/${id}/retry`, {}, await auth()); await load(); toast.success("Retry queued"); }
    catch (e) { toast.error(errMsg(e)); }
  };
  return <section className="space-y-4">
    <div className="flex items-center gap-4"><h2 className="text-3xl text-[var(--navy)]">Email notifications</h2>
      <button onClick={load} className="border px-3 py-1 text-sm">Refresh</button></div>
    {!items ? <p>Loading…</p> : items.length === 0 ? <p className="text-slate-600">No pending or failed notifications.</p> :
      items.map(item => <div key={item.id} className="bg-white border p-4 flex flex-wrap items-center gap-3">
        <span className="font-medium">{item.name}</span>
        <span className="text-sm text-slate-600">{item.notification.state} · {item.notification.attempts} attempts</span>
        {["failed", "retry"].includes(item.notification.state) && <button className="text-sm underline" onClick={() => retry(item.id)}>Retry</button>}
      </div>)}
  </section>;
}
