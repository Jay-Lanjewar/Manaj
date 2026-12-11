import { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { BALANCE_GASES, CYLINDER_OPTIONS, GAS_COMPONENTS, GAS_UNITS } from "@/data/site";

const NEW_ROW = () => ({ name: "", custom: "", value: "", unit: "ppm" });

export const formatMix = (rows, balance, cylinder, qty) => {
  const comps = rows.filter((r) => r.name && r.value)
    .map((r) => `${r.name.includes("specify") ? r.custom || r.name : r.name}: ${r.value} ${r.unit}`);
  if (!comps.length) return "";
  return [`Components: ${comps.join("; ")}`, balance && `Balance: ${balance}`, cylinder && `Cylinder: ${cylinder}`, qty && `Quantity: ${qty}`]
    .filter(Boolean).join(" | ");
};

const Row = ({ r, i, update, remove }) => (
  <div className="grid grid-cols-12 gap-2 items-center" data-testid={`gas-row-${i}`}>
    <select className="field col-span-12 sm:col-span-5" value={r.name} onChange={(e) => update(i, { name: e.target.value })} data-testid={`gas-component-${i}`}>
      <option value="">Component</option>{GAS_COMPONENTS.map((g) => <option key={g}>{g}</option>)}
    </select>
    {r.name.includes("specify") && <input className="field col-span-12 sm:col-span-5 sm:order-last" placeholder="Component name" value={r.custom} onChange={(e) => update(i, { custom: e.target.value })} data-testid={`gas-custom-${i}`} />}
    <input className="field col-span-5 sm:col-span-3" type="number" min="0" step="any" placeholder="Conc." value={r.value} onChange={(e) => update(i, { value: e.target.value })} data-testid={`gas-value-${i}`} />
    <select className="field col-span-5 sm:col-span-3" value={r.unit} onChange={(e) => update(i, { unit: e.target.value })} data-testid={`gas-unit-${i}`}>
      {GAS_UNITS.map((u) => <option key={u}>{u}</option>)}
    </select>
    <button type="button" onClick={() => remove(i)} className="col-span-2 sm:col-span-1 text-slate-400 hover:text-red-600 flex justify-center" aria-label="Remove component" data-testid={`gas-remove-${i}`}><Trash2 size={16} /></button>
  </div>
);

export const GasMixBuilder = ({ onChange, resetKey }) => {
  const [rows, setRows] = useState([NEW_ROW()]);
  const [balance, setBalance] = useState("N2 (Nitrogen)");
  const [cylinder, setCylinder] = useState("");
  const [qty, setQty] = useState("");

  useEffect(() => { setRows([NEW_ROW()]); setCylinder(""); setQty(""); }, [resetKey]);
  useEffect(() => { onChange(formatMix(rows, balance, cylinder, qty)); }, [rows, balance, cylinder, qty, onChange]);

  const update = (i, patch) => setRows(rows.map((r, j) => (j === i ? { ...r, ...patch } : r)));
  const remove = (i) => setRows(rows.length > 1 ? rows.filter((_, j) => j !== i) : [NEW_ROW()]);

  return (
    <div className="border border-dashed border-slate-300 bg-slate-50 p-4 sm:p-5 space-y-3" data-testid="gas-mix-builder">
      <p className="text-xs font-mono uppercase tracking-wider text-[var(--navy)]">Gas mixture builder (optional)</p>
      {rows.map((r, i) => <Row key={i} r={r} i={i} update={update} remove={remove} />)}
      {rows.length < 10 && (
        <button type="button" onClick={() => setRows([...rows, NEW_ROW()])} className="text-sm text-[var(--navy)] inline-flex items-center gap-1 hover:underline" data-testid="gas-add-component"><Plus size={14} />Add component</button>
      )}
      <div className="grid sm:grid-cols-3 gap-2 pt-2">
        <select className="field" value={balance} onChange={(e) => setBalance(e.target.value)} data-testid="gas-balance">
          {BALANCE_GASES.map((b) => <option key={b}>{b}</option>)}
        </select>
        <select className="field" value={cylinder} onChange={(e) => setCylinder(e.target.value)} data-testid="gas-cylinder">
          <option value="">Cylinder size</option>{CYLINDER_OPTIONS.map((c) => <option key={c}>{c}</option>)}
        </select>
        <input className="field" type="number" min="1" placeholder="Quantity (cylinders)" value={qty} onChange={(e) => setQty(e.target.value)} data-testid="gas-quantity" />
      </div>
    </div>
  );
};
