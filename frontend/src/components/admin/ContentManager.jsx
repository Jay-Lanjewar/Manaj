import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { toast } from "sonner";
import { API, errMsg } from "@/lib/api";

const fieldClass = "field mt-1";
const labels = {
  heading: "Heading", description: "Description", promotionHeading: "Promotion heading",
  promotionDescription: "Promotion description", actionLabel: "Enquiry button label",
  approach: "Company approach", mission: "Mission", vision: "Vision", email: "Company email",
  salesEmail: "Sales email", website: "Website address", phone: "Phone number",
  whatsapp: "WhatsApp number with country code", address: "Office address",
  name: "Product name", slug: "Product page link name", category: "Category", order: "Display order",
};
const slugify = value => value.toLowerCase().trim().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const Field = ({ label, value, onChange, multiline = false }) => (
  <label className="block text-sm font-medium text-slate-700">
    {label}
    {multiline
      ? <textarea rows={3} className={fieldClass} value={value || ""} onChange={e => onChange(e.target.value)} />
      : <input className={fieldClass} value={value || ""} onChange={e => onChange(e.target.value)} />}
  </label>
);
const MediaSelect = ({ label, value, media, kind = "image", onChange }) => (
  <label className="block text-sm font-medium text-slate-700">
    {label}
    <select className={fieldClass} value={value || ""} onChange={e => onChange(e.target.value)}>
      <option value="">None</option>
      {value && !media.some(m => m.url === value) && <option value={value}>Current file</option>}
      {media.filter(m => m.kind === kind).map(m => <option key={m.id} value={m.url}>{m.name}</option>)}
    </select>
  </label>
);

function SpecificationTable({ table, onChange }) {
  if (!table) return <button className="text-sm underline" onClick={() => onChange({ head: ["Specification"], rows: [[""]] })}>Add specification table</button>;
  const head = table.head || [];
  const rows = table.rows || [];
  const cell = (row, col, value) => {
    if (row === -1) onChange({ ...table, head: head.map((v, i) => i === col ? value : v) });
    else onChange({ ...table, rows: rows.map((r, i) => i === row ? r.map((v, j) => j === col ? value : v) : r) });
  };
  return <div className="space-y-2">
    <p className="text-sm font-medium">Specification table</p>
    <div className="overflow-x-auto">
      <div className="space-y-2 min-w-max">
        {[head, ...rows].map((r, i) => <div key={i} className="flex gap-2">
          {r.map((v, j) => <input key={j} className="field w-32" aria-label={i === 0 ? "Column heading" : "Table value"}
            value={v} onChange={e => cell(i - 1, j, e.target.value)} />)}
          {i > 0 && <button className="text-sm text-red-700" onClick={() => onChange({ ...table, rows: rows.filter((_, n) => n !== i - 1) })}>Remove</button>}
        </div>)}
      </div>
    </div>
    <div className="flex gap-4 text-sm">
      <button className="underline" onClick={() => onChange({ ...table, rows: [...rows, head.map(() => "")] })}>Add row</button>
      <button className="underline" onClick={() => onChange({ head: [...head, ""], rows: rows.map(r => [...r, ""]) })}>Add column</button>
      <button className="text-red-700" onClick={() => onChange(null)}>Remove table</button>
    </div>
  </div>;
}

function ProductEditor({ product, media, change }) {
  const [autoSlug, setAutoSlug] = useState(!product.slug);
  const patch = values => change({ ...product, ...values });
  const specs = product.specs || [];
  const setSpec = (i, j, value) => patch({ specs: specs.map((row, n) => n === i ? row.map((v, k) => k === j ? value : v) : row) });
  return (
    <section className="border border-slate-200 bg-white p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-xl font-semibold text-[var(--navy)]">{product.name || "New product"}</h3>
        <button className="text-sm underline" onClick={() => patch({ archived: !product.archived, visible: false })}>
          {product.archived ? "Restore product" : "Archive product"}
        </button>
      </div>
      <div className="grid md:grid-cols-2 gap-4">
        {["name", "slug", "category", "order"].map(k => <Field key={k} label={labels[k]} value={String(product[k] ?? "")}
          onChange={v => {
            if (k === "slug") setAutoSlug(false);
            patch({ [k]: k === "order" ? Number(v) : v, ...(k === "name" && autoSlug ? { slug: slugify(v) } : {}) });
          }} />)}
        <MediaSelect label="Primary photograph" value={product.image} media={media} onChange={v => patch({ image: v })} />
        <MediaSelect label="Secondary photograph" value={product.image2} media={media} onChange={v => patch({ image2: v })} />
      </div>
      <Field label="Description" multiline value={product.summary} onChange={v => patch({ summary: v })} />
      <Field label="Features, one per line" multiline value={(product.features || []).join("\n")} onChange={v => patch({ features: v.split("\n") })} />
      <div className="space-y-2">
        <p className="text-sm font-medium">Specifications</p>
        {specs.map((row, i) => <div key={i} className="grid grid-cols-[1fr_2fr_auto] gap-2">
          <input aria-label="Specification name" className="field" value={row[0] || ""} onChange={e => setSpec(i, 0, e.target.value)} />
          <input aria-label="Specification value" className="field" value={row[1] || ""} onChange={e => setSpec(i, 1, e.target.value)} />
          <button className="text-sm text-red-700" onClick={() => patch({ specs: specs.filter((_, n) => n !== i) })}>Remove</button>
        </div>)}
        <button className="text-sm text-[var(--navy)] underline" onClick={() => patch({ specs: [...specs, ["", ""]] })}>Add specification</button>
      </div>
      <SpecificationTable table={product.table} onChange={v => patch({ table: v })} />
      <Field label="Additional note" multiline value={product.note} onChange={v => patch({ note: v })} />
      {product.archived && <p className="text-sm text-slate-600">Archived product</p>}
      <label className="flex items-center gap-2 text-sm"><input type="checkbox" disabled={product.archived} checked={product.visible}
        onChange={e => patch({ visible: e.target.checked })} /> Visible on website</label>
    </section>
  );
}

export function ContentManager({ auth }) {
  const [draft, setDraft] = useState(null);
  const [revision, setRevision] = useState("none");
  const [publishedRevision, setPublishedRevision] = useState("none");
  const [history, setHistory] = useState([]);
  const [loadError, setLoadError] = useState(false);
  const [media, setMedia] = useState([]);
  const [tab, setTab] = useState("Website content");
  const [dirty, setDirty] = useState(false);
  const [preview, setPreview] = useState(false);
  const [busy, setBusy] = useState(false);
  const loadMedia = useCallback(async () => {
    setMedia((await axios.get(`${API}/admin/media`, await auth())).data);
  }, [auth]);
  const loadDraft = useCallback(async () => {
    const r = await axios.get(`${API}/admin/content/draft`, await auth());
    setDraft(r.data.content);
    setRevision(r.data.revision);
    setPublishedRevision(r.data.published_revision);
    setDirty(false);
    setLoadError(false);
  }, [auth]);
  const loadHistory = useCallback(async () => {
    setHistory((await axios.get(`${API}/admin/content/history`, await auth())).data);
  }, [auth]);
  useEffect(() => {
    let active = true;
    (async () => {
      try {
        await loadDraft();
      } catch (e) { if (active) { setLoadError(true); toast.error(errMsg(e)); } return; }
      if (active) {
        try { await Promise.all([loadMedia(), loadHistory()]); }
        catch (e) { toast.error(errMsg(e)); }
      }
    })();
    return () => { active = false; };
  }, [auth, loadMedia, loadDraft, loadHistory]);
  const edit = updater => { setDraft(updater); setDirty(true); };
  const section = (name, key, value) => edit(d => ({ ...d, [name]: { ...d[name], [key]: value } }));
  const product = (i, value) => edit(d => ({ ...d, products: d.products.map((p, n) => n === i ? value : p) }));
  const save = async () => {
    setBusy(true);
    try {
      const r = await axios.put(`${API}/admin/content/draft`, { content: draft, revision }, await auth());
      setRevision(r.data.revision); setDirty(false); toast.success("Draft saved");
    }
    catch (e) { toast.error(errMsg(e)); }
    finally { setBusy(false); }
  };
  const publish = async () => {
    if (!window.confirm("Publish the saved draft to the public website?")) return;
    setBusy(true);
    try {
      const r = await axios.post(`${API}/admin/content/publish`,
        { draft_revision: revision, published_revision: publishedRevision }, await auth());
      setPublishedRevision(r.data.revision);
      toast.success("Website content published");
      await loadHistory();
    }
    catch (e) { toast.error(errMsg(e)); }
    finally { setBusy(false); }
  };
  const reload = async () => {
    if (dirty && !window.confirm("Discard your unsaved changes and reload the shared draft?")) return;
    setBusy(true);
    try { await loadDraft(); await loadHistory(); toast.success("Draft reloaded"); }
    catch (e) { toast.error(errMsg(e)); }
    finally { setBusy(false); }
  };
  const restore = async id => {
    if (!window.confirm("Copy this published version into the shared draft? The public website will stay unchanged.")) return;
    setBusy(true);
    try {
      await axios.post(`${API}/admin/content/restore`, { revision: id, draft_revision: revision }, await auth());
      await loadDraft(); toast.success("Previous version copied to draft");
    } catch (e) { toast.error(errMsg(e)); }
    finally { setBusy(false); }
  };
  const upload = async e => {
    const file = e.target.files?.[0];
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    setBusy(true);
    try { await axios.post(`${API}/admin/media`, body, await auth()); await loadMedia(); toast.success("Media uploaded"); }
    catch (err) { toast.error(errMsg(err)); }
    finally { setBusy(false); e.target.value = ""; }
  };
  if (!draft) return loadError ? <button onClick={reload} className="p-6 underline">Retry loading website content</button> : <p className="p-6">Loading website content…</p>;
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-2">
        {["Website content", "Products", "Media"].map(t => <button key={t} onClick={() => setTab(t)}
          className={`px-4 py-2 text-sm ${tab === t ? "bg-[var(--navy)] text-white" : "bg-white border"}`}>{t}</button>)}
      </div>
      {tab === "Website content" && ["home", "company", "contact"].map(name => (
        <section key={name} className="bg-white border border-slate-200 p-5 space-y-3">
          <h3 className="text-xl font-semibold capitalize text-[var(--navy)]">{name}</h3>
          {Object.entries(draft[name]).filter(([key]) => key !== "phoneHref").map(([key, value]) => <Field key={key} label={labels[key] || key} value={value}
            multiline={value.length > 90} onChange={v => {
              if (key === "phone") edit(d => ({ ...d, contact: { ...d.contact, phone: v, phoneHref: v.replace(/[^+0-9]/g, "") } }));
              else section(name, key, v);
            }} />)}
        </section>
      ))}
      {tab === "Products" && <>
        {draft.products.map((p, i) => <ProductEditor key={i} product={p} media={media} change={v => product(i, v)} />)}
        <button className="border px-4 py-2" onClick={() => edit(d => ({ ...d, products: [...d.products,
          { slug: "", name: "", category: "", summary: "", image: "", image2: "", features: [], specs: [], visible: false, order: d.products.length }] }))}>Add product</button>
      </>}
      {tab === "Media" && <section className="space-y-4 bg-white border p-5">
        <label className="block text-sm font-medium">Upload JPEG, PNG, WebP or PDF, up to 20 MB
          <input type="file" accept="image/jpeg,image/png,image/webp,application/pdf" disabled={busy} onChange={upload} className="block mt-2" />
        </label>
        <p className="text-sm text-slate-600">Uploaded and bundled files can be reused in product and branding fields.</p>
        <MediaSelect label="Manaj logo" value={draft.branding.manajLogo} media={media} onChange={v => section("branding", "manajLogo", v)} />
        <MediaSelect label="CERGAZ logo" value={draft.branding.cergazLogo} media={media} onChange={v => section("branding", "cergazLogo", v)} />
        <MediaSelect label="Brochure" kind="pdf" value={draft.branding.brochure} media={media} onChange={v => section("branding", "brochure", v)} />
        <ul className="text-sm space-y-1">{media.map(m => <li key={m.id}><a href={m.url} target="_blank" rel="noreferrer" className="underline">{m.name}</a></li>)}</ul>
      </section>}
      <div className="flex flex-wrap gap-3 items-center">
        <button disabled={busy || !dirty} onClick={save} className="bg-[var(--navy)] text-white px-4 py-2 disabled:opacity-50">Save draft</button>
        <button disabled={busy || dirty} onClick={publish} className="bg-[var(--green)] px-4 py-2 disabled:opacity-50">Publish saved draft</button>
        <button onClick={() => setPreview(!preview)} className="border px-4 py-2">{preview ? "Close preview" : "Preview draft"}</button>
        <button disabled={busy} onClick={reload} className="border px-4 py-2">Reload shared draft</button>
        {dirty && <span className="text-sm text-slate-600">Unsaved changes</span>}
      </div>
      <section className="bg-white border p-5 space-y-2">
        <h3 className="text-xl font-semibold">Published history</h3>
        <p className="text-sm text-slate-600">Restore a previous version to the draft, then preview and publish it.</p>
        {history.length === 0 ? <p className="text-sm">No previous versions yet.</p> : history.map(h =>
          <div key={h.revision} className="flex flex-wrap items-center gap-3 text-sm">
            <span>{h.published_at ? new Date(h.published_at).toLocaleString() : "Original website content"}</span>
            <button disabled={busy || dirty} onClick={() => restore(h.revision)} className="underline">Restore to draft</button>
          </div>)}
      </section>
      {preview && <section className="bg-white border p-6 space-y-3">
        <p className="text-xs uppercase text-slate-500">Draft preview</p>
        <h2 className="text-3xl text-[var(--navy)]">{draft.home.heading}</h2><p>{draft.home.description}</p>
        <h3 className="text-xl">{draft.home.promotionHeading}</h3><p>{draft.home.promotionDescription}</p>
        <h3 className="text-xl">{draft.company.heading}</h3><p>{draft.company.description}</p>
        <p>{draft.contact.address} · {draft.contact.email}</p>
        <ul>{draft.products.filter(p => p.visible).sort((a, b) => a.order - b.order).map(p => <li key={p.slug}>{p.name} — {p.summary}</li>)}</ul>
      </section>}
    </div>
  );
}
