export const MANAJ_LOGO = "https://customer-assets-rejwkqb3.emergentagent.net/job_afd06c3a-166d-4933-9f28-bb43b7992c47/artifacts/93a3f93ba432d2ae_Manaj%20logo%201.jpg.jpeg";
export const CERGAZ_LOGO = "https://customer-assets-rejwkqb3.emergentagent.net/job_afd06c3a-166d-4933-9f28-bb43b7992c47/artifacts/8c4458daea2519f4_Apprved%20CERGAZ%20logo%20design.jpg.jpeg";

// Edit contact details here
export const CONTACT = {
  email: "manish@manaj.in",
  salesEmail: "sales@manaj.in",
  website: "www.manaj.in",
  phone: "+91 79771 54291",
  phoneHref: "tel:+917977154291",
  whatsapp: "917977154291",
  address: "Shed No-1, Plot No-3, Gat No-409, Shenolikar Industrial Estate, Village Bhare, Tal-Mulshi, District-Pune-412115",
};

export const BROCHURE_URL = "https://customer-assets-lqy194kg.emergentagent.net/job_cergaz-calibration--50vvdsg0/artifacts/11781e7b9bbcc503_CERGAZ%20By%20Manaj-%20Brochure.pdf";
export const INDUSTRY_PHOTOS = {
  "Oil & Gas": "oil-gas", "Chemicals & Specialty Chemicals": "chemicals", "Environmental Monitoring": "environmental",
  "Healthcare & Medical Diagnostics": "healthcare", "Automotive & Emission Testing": "automotive", "Electronics & Semiconductors": "electronics",
  "Power Generation & Energy": "power", "Research & Analytical Laboratories": "research", "Food & Beverage": "food",
};
export const whatsappLink = (text = "Hello Manaj, I have an enquiry about CERGAZ products.") =>
  `https://wa.me/${CONTACT.whatsapp}?text=${encodeURIComponent(text)}`;

export const GAS_COMPONENTS = [
  "H2S", "CO", "CO2", "O2", "CH4 (Methane)", "i-C4 (Isobutane)", "C3H8 (Propane)", "H2", "SO2", "NO", "NO2",
  "NH3", "Cl2", "C2H6 (Ethane)", "n-C4 (Butane)", "Benzene", "Toluene", "Ethanol", "VOC (specify)", "Other (specify)",
];
export const GAS_UNITS = ["ppm", "ppb", "% vol", "% LEL", "mol %"];
export const BALANCE_GASES = ["N2 (Nitrogen)", "Air", "Ar (Argon)", "He (Helium)", "H2 (Hydrogen)", "CH4 (Methane)"];
export const CYLINDER_OPTIONS = ["17L disposable", "34L disposable", "58L disposable", "60L disposable", "112L disposable", "118L disposable", "120L disposable", "Refillable cylinder", "Not sure"];

export const TAGLINE = "Precision Engineered. Safety Assured.";

export const INDUSTRIES = [
  "Oil & Gas", "Refining & Petrochemicals", "Natural Gas & LNG", "Chemicals & Specialty Chemicals",
  "Environmental Monitoring", "Pharmaceuticals & Biotechnology", "Healthcare & Medical Diagnostics",
  "Automotive & Emission Testing", "Electronics & Semiconductors", "Power Generation & Energy",
  "Aerospace & Defence", "Research & Analytical Laboratories", "Refrigeration & HVAC", "Food & Beverage",
];

const P = "/products";

export const PRODUCTS = [
  {
    slug: "calibration-gas-standards",
    name: "Calibration Gas Standards",
    category: "Calibration Gases",
    image: `${P}/cal-collection.webp`,
    summary: "Calibration gases in refillable cylinders for analytical instrument calibration, emission monitoring, oil, gas & refining applications and specialty custom mixtures.",
    features: [
      "GC / GC-FID / GC-TCD, NDIR and UV-DOAS analyzer calibration mixtures",
      "CEMS calibration gases, stack gas mixtures, zero & span gases, ambient air standards, DGA & TOGA standards",
      "Natural gas composition standards, Refinery Gas Analyzer (RGA) mixtures, H₂S and sulphur compound standards",
      "Calibration gas standards for mudlogging analysis and process gas analysers",
      "High-purity single-component gases and low-concentration ppm/ppb mixtures",
      "CDQC (CO₂ plant) standards: sulphur, oxygenates & aromatics, hydrocarbons gas mix",
    ],
    specs: [],
  },
  {
    slug: "disposable-calibration-gas-cylinders",
    name: "Disposable Calibration Gas Cylinders",
    category: "Calibration Gases",
    image: `${P}/cal-display.webp`,
    summary: "Calibration gases in disposable and portable cylinders from 17 L to 120 L, all fitted with C10 valves — ideal for gas detector bump testing and field calibration.",
    features: [
      "Four and five gas mixes of H₂S / CO / CO₂ / SO₂ / CH₄ or i-C₄ (LEL) / O₂ with N₂ balance",
      "Single component H₂S mixtures and LEL mixtures of CH₄, H₂ and various hydrocarbons",
      "Single mixes of CO / NO / SO₂ in N₂, and CO / CH₄ / CO₂ in N₂",
      "Aromatic components, alcohol standards (e.g. ethanol), VOCs and custom mixtures",
    ],
    table: {
      head: ["Size", "Gas Vol", "Pressure", "Dimensions", "Weight", "Valve"],
      rows: [
        ["120L", "120 Ltrs", "1090 psi", "14.5″ x 3.54″", "1.7 kg", "C10"],
        ["118L", "118 Ltrs", "1070 psi", "14.5″ x 3.54″", "1.6 kg", "C10"],
        ["112L", "112 Ltrs", "1000 psi", "14.5″ x 3.54″", "1.6 kg", "C10"],
        ["60L", "60 Ltrs", "550 psi", "14.5″ x 3.54″", "1.5 kg", "C10"],
        ["58L", "58 Ltrs", "525 psi", "14.5″ x 3.54″", "1.5 kg", "C10"],
        ["34L", "34 Ltrs", "1000 psi", "9.45″ x 2.56″", "0.9 kg", "C10"],
        ["17L", "17 Ltrs", "250 psi", "10″ x 2.6″", "1.0 kg", "C10"],
      ],
    },
    specs: [],
  },
  {
    slug: "fixed-flow-regulators",
    name: "Fixed Flow Regulators",
    category: "Flow Regulators (C10)",
    image: `${P}/fixed-flow.webp`,
    summary: "Single-stage, preset constant flow regulator for C10-valve disposable and portable cylinders.",
    features: ["Customer-specified fixed flow: 0.1–8.0 L/min", "Body, cap & piston in SS or Brass", "PTFE and Viton seats / seals", "12 months warranty"],
    specs: [["Model", "CG-FFR-C10"], ["Max. inlet pressure", "1,200 psig / 83 bar"], ["Connections", "Inlet: 5/8\" × 18 UN C10; outlet: 3/16\" barb, 4.8 mm"], ["Pressure gauge", "0–1500 psi; SS"], ["Weight", "0.28 kg"]],
  },
  {
    slug: "dial-a-flow-regulators",
    name: "Dial-a-Flow Regulators",
    category: "Flow Regulators (C10)",
    image: `${P}/dial-a-flow.webp`,
    summary: "Single-stage regulator with manually selectable preset flow for C10-valve cylinders.",
    features: ["Three calibrated scales: 0–8, 0–3 and 0–15 L/min", "Body, neck & piston in SS or Brass; black anodised aluminium bonnet", "PTFE, Viton & Buna-N seats / seals", "12 months warranty"],
    specs: [["Model", "CG-DAFR-C10"], ["Max. inlet pressure", "1,200 psig / 83 bar"], ["Connections", "Inlet: 5/8\" × 18 UN C10; outlet: 3/16\" barb, 4.8 mm"], ["Pressure gauge", "0–1500 psi; SS"], ["Weight", "0.38 kg"]],
  },
  {
    slug: "demand-flow-regulators",
    name: "Demand Flow Regulators",
    category: "Flow Regulators (C10)",
    image: `${P}/demand-flow.webp`,
    summary: "Demand-operated regulator that supplies gas on instrument demand and shuts off automatically — ideal for pump-based instruments.",
    features: ["3.0 L/min; vacuum required", "Body, neck & piston in SS or Brass", "Viton diaphragm; Teflon & Viton seats/seals", "12 months warranty"],
    specs: [["Model", "CG-DFR-C10"], ["Max. inlet pressure", "1,200 psig / 83 bar"], ["Connections", "Inlet: 5/8\" × 18 UN C10; outlet: 3/16\" barb, 4.8 mm"], ["Pressure gauge", "0–1500 psi; SS"], ["Weight", "0.43 kg"]],
  },
  {
    slug: "ss-pressure-regulators",
    name: "Single & Double Stage SS Pressure Regulators",
    category: "Pressure Regulators",
    image: `${P}/ss-double.webp`,
    image2: `${P}/ss-single.webp`,
    summary: "Single-stage (CG-SS1S) and double-stage (CG-SS2S) stainless-steel diaphragm regulators for calibration gases, analytical instruments and specialty gas systems.",
    features: ["SS316 wetted construction with SS316 diaphragm", "PTFE sealing and 100 micron inlet filter", "SS316 safety relief valve, set at 12 bar", "Monel / Inconel / electropolished SS and Hastelloy diaphragm available on request"],
    specs: [["Models", "CG-SS1S (single) / CG-SS2S (double)"], ["Max. inlet pressure", "200 bar (280 bar gauge)"], ["Max. outlet pressure", "10 bar (16 bar gauge)"], ["Inlet connection", "CGA / BS / DIN"], ["Outlet connection", "1/4\" NPTF; ¼″ OD; 1/8″ OD"], ["Max. flow", "300 LPM @ 10 bar"], ["Body diameter", "50 mm"]],
    note: "Gauge ranges, pressure limits and connection standards are confirmed against the specific order configuration before supply.",
  },
  {
    slug: "piston-type-regulators",
    name: "High Pressure Piston Type Regulators",
    category: "Pressure Regulators",
    image: `${P}/piston.webp`,
    image2: `${P}/piston-single.webp`,
    summary: "Single and double stage piston regulators engineered for reliable pressure reduction from high-pressure cylinders, delivering stable outlet pressure, excellent leak integrity and long service life.",
    features: ["Precision piston sensing element, bubble-tight leak rate", "SS316 / SS316L body, SS316 bonnet; PTFE / PCTFE / PEEK seat", "Rear entry, side entry, panel mount, outlet & relief valve options", "Oxygen clean (optional); CGA / DIN / BSP connections; custom configurations"],
    specs: [["Max. inlet pressure", "Up to 400 bar"], ["Outlet ranges", "0–10, 0–25, 0–50, 0–100, 0–250, 0–400 bar"], ["Ports", "1/4\" NPT(F) inlet / outlet / gauge"], ["Operating temperature", "-30°C to +74°C"], ["Weight", "2.0 to 4 kg (approx.)"]],
  },
  {
    slug: "double-ended-sampling-cylinders",
    name: "Double Ended Sampling Cylinders",
    category: "Sampling",
    image: `${P}/sampling-1.webp`,
    image2: `${P}/sampling-2.webp`,
    summary: "316 stainless steel double ended sampling cylinders with non-rotating stem needle valves, hydrostatic and leak tested, from 50 mL to 1000 mL.",
    features: ["316 SS construction, corrosion resistant", "Non-rotating stem needle valves (forged tee)", "High pressure design, leak tight, pressure tested", "Electropolished internal surface (optional); custom lengths & volumes"],
    specs: [["Material", "SS316 / SS316L"], ["Pressure rating", "Up to 5000 psi (depending on configuration)"], ["Capacities", "50, 75, 150, 300, 500, 1000 mL"], ["End connections", "1/4\", 1/2\", tube ends, NPT"], ["Testing", "Hydrostatic & leak tested"]],
  },
];

export const PRODUCT_NAMES = [...PRODUCTS.map((p) => p.name), "Custom Gas Mixtures", "Other / Not sure"];
export const GAS_PRODUCTS = ["Calibration Gas Standards", "Disposable Calibration Gas Cylinders", "Custom Gas Mixtures"];
