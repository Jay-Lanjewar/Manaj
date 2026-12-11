import { BALANCE_GASES, CYLINDER_OPTIONS, GAS_COMPONENTS } from "@/data/site";
import { formatMix } from "@/components/site/GasMixBuilder";

const DONE = "Done adding components";
const COMPONENT_OPTS = GAS_COMPONENTS.filter((g) => !g.includes("specify"));
const UNIT_MAP = { ppm: "ppm", ppb: "ppb", "%vol": "% vol", "%lel": "% LEL", lel: "% LEL", "mol%": "mol %", "%": "% vol" };
const CONC_RE = /^(\d+(?:\.\d+)?)\s*(ppm|ppb|%\s*vol|%\s*lel|lel|mol\s*%|%)$/i;

export const MIX_ASK = { text: "Would you like to list the gas components and concentrations for your mixture? It helps us quote accurately.", opts: ["Yes, specify mixture", "Skip"] };

const componentPrompt = (rows) => ({
  text: rows.length ? `Added. Components so far: ${rows.map((r) => `${r.name} ${r.value} ${r.unit}`).join(", ")}. Add another or tap Done.` : "Select a gas component, or type its name:",
  opts: rows.length ? [DONE, ...COMPONENT_OPTS] : COMPONENT_OPTS,
});

// Returns { mix, text, opts, gas } — mix=null means the mixture flow ended; gas is the formatted mixture (or "")
export const mixReply = (mix, text) => {
  if (mix.stage === "ask") {
    if (/^(yes|y)/i.test(text)) return { mix: { stage: "component", rows: [] }, ...componentPrompt([]) };
    return { mix: null, gas: "" };
  }
  if (mix.stage === "component") {
    if (text === DONE && mix.rows.length) return { mix: { ...mix, stage: "balance" }, text: "Which balance gas?", opts: BALANCE_GASES };
    return { mix: { ...mix, stage: "conc", current: text.slice(0, 60) }, text: `Concentration of ${text.slice(0, 60)}? e.g. "25 ppm", "2.5 % vol" or "50 % LEL".`, opts: [] };
  }
  if (mix.stage === "conc") {
    const m = text.replace(/\s+/g, " ").match(CONC_RE);
    if (!m) return { mix, text: 'Please enter a number with a unit, e.g. "25 ppm", "100 ppb", "2.5 % vol", "50 % LEL" or "5 mol %".', opts: [] };
    const rows = [...mix.rows, { name: mix.current, value: m[1], unit: UNIT_MAP[m[2].toLowerCase().replace(/\s+/g, "")] }];
    if (rows.length >= 10) return { mix: { stage: "balance", rows }, text: "That's 10 components. Which balance gas?", opts: BALANCE_GASES };
    return { mix: { stage: "component", rows }, ...componentPrompt(rows) };
  }
  if (mix.stage === "balance") return { mix: { ...mix, stage: "cylinder", balance: text.slice(0, 40) }, text: "Preferred cylinder size?", opts: CYLINDER_OPTIONS };
  if (mix.stage === "cylinder") return { mix: { ...mix, stage: "qty", cylinder: text.slice(0, 40) }, text: "How many cylinders do you need? (type '-' to skip)", opts: ["-"] };
  const qty = text === "-" ? "" : text;
  if (qty && !/^\d{1,6}$/.test(qty)) return { mix, text: "Please enter a whole number, or '-' to skip.", opts: ["-"] };
  return { mix: null, gas: formatMix(mix.rows, mix.balance, mix.cylinder, qty) };
};
