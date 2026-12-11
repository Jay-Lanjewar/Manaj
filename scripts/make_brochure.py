"""Builds frontend/public/CERGAZ-Brochure.pdf from the brochure content. Run: python scripts/make_brochure.py"""
import os
import tempfile
import urllib.request
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

NAVY = colors.HexColor("#12408E")
DEEP = colors.HexColor("#0A1F44")
GREEN = colors.HexColor("#5CB247")
GREY = colors.HexColor("#E8ECF1")
PROD = "/app/frontend/public/products"
OUT = "/app/frontend/public/CERGAZ-Brochure.pdf"
LOGOS = {
    "manaj": "https://customer-assets-rejwkqb3.emergentagent.net/job_afd06c3a-166d-4933-9f28-bb43b7992c47/artifacts/93a3f93ba432d2ae_Manaj%20logo%201.jpg.jpeg",
    "cergaz": "https://customer-assets-rejwkqb3.emergentagent.net/job_afd06c3a-166d-4933-9f28-bb43b7992c47/artifacts/8c4458daea2519f4_Apprved%20CERGAZ%20logo%20design.jpg.jpeg",
}
TMP = tempfile.mkdtemp()
W = A4[0] - 36 * mm

H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, textColor=NAVY, spaceAfter=4, leading=26)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, textColor=NAVY, spaceBefore=8, spaceAfter=4)
EY = ParagraphStyle("ey", fontName="Helvetica-Bold", fontSize=8, textColor=GREEN, spaceAfter=2, leading=10)
BODY = ParagraphStyle("b", fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#1f2937"), spaceAfter=5)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8, leading=11)
CELL = ParagraphStyle("c", parent=BODY, fontSize=8, leading=10.5, spaceAfter=0)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)


def img(name, width, height=None):
    path = name
    if not os.path.isabs(name):
        path = os.path.join(TMP, name + ".jpg")
        PILImage.open(f"{PROD}/{name}.webp").convert("RGB").save(path, quality=88)
    w, h = PILImage.open(path).size
    height = height or width * h / w
    if width * h / w > height:
        width = height * w / h
    return Image(path, width=width, height=height)


def logo(key):
    path = os.path.join(TMP, key + ".jpg")
    urllib.request.urlretrieve(LOGOS[key], path)
    return path


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), CELLB if header and i == 0 else CELL) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    t.setStyle(TableStyle(style))
    return t


def kv(rows):
    return table([["Parameter", "Specification"]] + rows, [W * 0.35, W * 0.65])


def bullets(items, style=BODY):
    return [Paragraph(f"<font color='#5CB247'>&#9632;</font>&nbsp; {i}", style) for i in items]


def section(eyebrow, title):
    return [Paragraph(eyebrow.upper(), EY), Paragraph(title, H1), Spacer(1, 4)]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], 10 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(18 * mm, 3.8 * mm, "CERGAZ is a brand of Manaj Advanced Materials LLP  |  Precision Engineered. Safety Assured.")
    canvas.drawRightString(A4[0] - 18 * mm, 3.8 * mm, f"manish@manaj.in  |  +91 79771 54291   {doc.page}")
    canvas.restoreState()


def cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(DEEP)
    canvas.rect(0, 0, A4[0], A4[1] * 0.42, stroke=0, fill=1)
    canvas.setFillColor(GREEN)
    canvas.rect(0, A4[1] * 0.42, A4[0], 2.5 * mm, stroke=0, fill=1)
    canvas.restoreState()


def build():
    s = []
    # Cover
    s += [Spacer(1, 18 * mm), img(logo("cergaz"), W * 0.75), Spacer(1, 6 * mm),
          Paragraph("Brand by Manaj Advanced Materials LLP", ParagraphStyle("cv", parent=H2, alignment=1, fontSize=15)),
          Paragraph("Calibration Gas Standards &amp; Gas-Handling Solutions", ParagraphStyle("cv2", parent=BODY, alignment=1, fontSize=11)),
          Spacer(1, 10 * mm), img("cal-display", W * 0.62, 72 * mm), Spacer(1, 14 * mm),
          img(logo("manaj"), W * 0.5),
          Paragraph("<font color='white'>Precision Engineered. Safety Assured.</font>", ParagraphStyle("cv3", parent=H2, alignment=1)),
          PageBreak()]
    # Who we are
    s += section("Who we are", "The Trusted Experts in Calibration Gases &amp; Gas-Handling Solutions")
    s += [Paragraph(t, BODY) for t in [
        "Manaj Advanced Materials LLP is a specialty gas and gas-handling solutions company founded by highly experienced industry professionals, with a vision to address the growing market demand for quality products, cost-effective solutions and reliable global supply chains.",
        "Under our flagship brand <b>CERGAZ</b>, we specialize in calibration gas standards and offer a comprehensive range of gas-handling products, including disposable calibration gas cylinders, pressure regulators, sampling cylinders and engineered sampling systems.",
        "With a focus on technical precision, product reliability and safety, we combine in-house manufacturing capabilities with established manufacturing partnerships to deliver application-specific solutions to customers across diverse industries.",
        "Our approach is driven by a simple philosophy: <b>Precision Engineered. Safety Assured.</b>"]]
    s += [Spacer(1, 6)] + section("Industries we serve", "Precision Gas Standards &amp; Gas-Handling Equipment for a Safer, Cleaner and More Efficient World")
    ind = ["Oil &amp; Gas", "Refining &amp; Petrochemicals", "Natural Gas &amp; LNG", "Chemicals &amp; Specialty Chemicals",
           "Environmental Monitoring", "Pharmaceuticals &amp; Biotechnology", "Healthcare &amp; Medical Diagnostics",
           "Automotive &amp; Emission Testing", "Electronics &amp; Semiconductors", "Power Generation &amp; Energy",
           "Aerospace &amp; Defence", "Research &amp; Analytical Laboratories", "Refrigeration &amp; HVAC", "Food &amp; Beverage"]
    rows = [[Paragraph(f"<font color='#5CB247'>&#9632;</font> {ind[i]}", CELL), Paragraph(f"<font color='#5CB247'>&#9632;</font> {ind[i + 7]}", CELL)] for i in range(7)]
    t = Table(rows, colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREY), ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.white), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    s += [t, PageBreak()]
    # Refillable calibration gases
    s += section("CERGAZ calibration gases", "Calibration Gases in Refillable Cylinders") + [img("cal-collection", W, 55 * mm), Spacer(1, 6)]
    groups = [
        ("1. Analytical Instrument Calibration", ["GC / GC-FID / GC-TCD calibration mixtures", "NDIR analyzer calibration gases", "UV-DOAS analyzer calibration gases", "Multi-component gas mixtures"]),
        ("2. Emission Monitoring &amp; Environmental Analysis", ["CEMS calibration gases", "Stack gas analysis mixtures", "Zero and span gases", "Ambient air monitoring standards", "DGA &amp; TOGA standards"]),
        ("3. Oil, Gas &amp; Refining Applications", ["Natural gas composition standards", "Refinery Gas Analyzer (RGA) calibration gas mixtures", "H<sub>2</sub>S and other sulphur compound standards", "Process gas analyser calibration mixtures", "Calibration gas standards for mudlogging analysis"]),
        ("4. Specialty &amp; Custom Gas Mixtures", ["High-purity single-component gases", "Custom multi-component mixtures", "Low-concentration ppm/ppb mixtures", "Application-specific reference gas mixtures"]),
        ("5. Calibration Gas Mixtures for CDQC (CO<sub>2</sub> Plant Standards)", ["Sulphur gas standard", "Oxygenates and aromatics gas standard", "Hydrocarbons gas mix standard"]),
    ]
    cols = [[], []]
    for i, (h, items) in enumerate(groups):
        cols[0 if i in (0, 1, 4) else 1] += [Paragraph(h, H2)] + bullets(items, SMALL)
    t = Table([[cols[0], cols[1]]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s += [t, PageBreak()]
    # Disposable cylinders
    s += section("CERGAZ calibration gases", "Calibration Gases in Disposable &amp; Portable Cylinders") + [img("cal-display", W * 0.6, 62 * mm), Spacer(1, 4), Paragraph("Cylinder Sizes", H2)]
    s += [table([["Cylinder Size", "Gas Vol", "Pressure", "Dimensions", "Weight", "Valve"],
                 ["112L", "112 Ltrs", "1000 psi", '14.5" x 3.54"', "1.6 kg", "C10"], ["118L", "118 Ltrs", "1070 psi", '14.5" x 3.54"', "1.6 kg", "C10"],
                 ["120L", "120 Ltrs", "1090 psi", '14.5" x 3.54"', "1.7 kg", "C10"], ["58L", "58 Ltrs", "525 psi", '14.5" x 3.54"', "1.5 kg", "C10"],
                 ["60L", "60 Ltrs", "550 psi", '14.5" x 3.54"', "1.5 kg", "C10"], ["34L", "34 Ltrs", "1000 psi", '9.45" x 2.56"', "0.9 kg", "C10"],
                 ["17L", "17 Ltrs", "250 psi", '10" x 2.6"', "1.0 kg", "C10"]], [W / 6] * 6)]
    s += [Paragraph("List of Calibration Gases", H2)]
    gases = ["Four gas mix of H2S/CO/CH4 (LEL)/O2 with N2 balance", "Four gas mix of H2S/CO/i-C4 (LEL)/O2 with N2 balance",
             "Five gas mix of H2S/CO/CO2/CH4 (LEL)/O2 with N2 balance", "Five gas mix of H2S/CO/CO2/i-C4 (LEL)/O2 with N2 balance",
             "Five gas mix of H2S/CO/SO2/CH4 (LEL)/O2 with N2 balance", "Single component H2S mixtures", "LEL mixtures of methane (CH4)",
             "LEL mixtures of hydrogen (H2)", "LEL mixtures of various hydrocarbons (HCs)", "Single mix of CO / NO / SO2 in N2",
             "Mix of CO/CH4/CO2 in N2", "Single mix of aromatic gas components", "Single mix of alcohol standard like ethanol",
             "Single mix of VOCs", "Other custom mixtures"]
    b = bullets(gases, SMALL)
    t = Table([[b[:8], b[8:]]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s += [t, PageBreak()]
    # Flow regulators
    s += section("Pressure &amp; flow regulators", "Flow Regulators for (C10 Valve) Disposable &amp; Portable Cylinders")
    pics = Table([[img("fixed-flow", W / 3 - 8, 48 * mm), img("dial-a-flow", W / 3 - 8, 48 * mm), img("demand-flow", W / 3 - 8, 48 * mm)],
                  [Paragraph("<b>FIXED FLOW REGULATOR</b><br/>Preset constant flow", CELL), Paragraph("<b>DIAL-A-FLOW REGULATOR</b><br/>Adjustable / variable preset flow", CELL), Paragraph("<b>DEMAND FLOW REGULATOR</b><br/>On-demand flow", CELL)]],
                 colWidths=[W / 3] * 3)
    pics.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    s += [pics, Paragraph("Technical Specifications", H2)]
    conn = 'Inlet: 5/8" x 18 UN C10; outlet: 3/16" barb, 4.8 mm'
    s += [table([["", "Fixed Flow", "Dial-a-Flow", "Demand Flow"],
                 ["Model", "CG-FFR-C10", "CG-DAFR-C10", "CG-DFR-C10"],
                 ["Function", "Single-stage, preset constant flow", "Single-stage; manually selectable preset flow", "Demand-operated; supplies gas on instrument demand and shuts off automatically"],
                 ["Flow", "Customer-specified fixed flow: 0.1–8.0 L/min", "Three calibrated scales: 0–8, 0–3 and 0–15 L/min", "3.0 L/min; vacuum required"],
                 ["Construction", "Body, cap &amp; piston: SS or Brass", "Body, neck &amp; piston: SS or Brass; bonnet: black anodised aluminium", "Body, neck &amp; piston: SS or Brass"],
                 ["Seats / seals", "PTFE and Viton", "PTFE, Viton &amp; Buna-N", "Viton diaphragm; Teflon &amp; Viton seats/seals"],
                 ["Max. inlet pressure", "1,200 psig / 83 bar", "1,200 psig / 83 bar", "1,200 psig / 83 bar"],
                 ["Connections", conn, conn, conn], ["Pressure gauge", "0–1500 psi; SS", "0–1500 psi; SS", "0–1500 psi; SS"],
                 ["Weight", "0.28 kg", "0.38 kg", "0.43 kg"], ["Warranty", "12 months", "12 months", "12 months"]],
                [W * 0.19, W * 0.27, W * 0.27, W * 0.27])]
    s += [Spacer(1, 4), Paragraph("<b>Typical applications:</b> Calibration gas delivery | Gas detector calibration | Pump-based instruments | Handheld gas detectors | Analytical and laboratory systems", SMALL), PageBreak()]
    # SS regulators
    s += section("Pressure regulators", "SS Pressure Regulators — Single &amp; Double Stage")
    s += [Paragraph("Designed for calibration gases, analytical instruments and specialty gas systems. Both models feature SS316 wetted construction and diaphragm-type pressure control.", BODY)]
    pics = Table([[img("ss-single", W / 2 - 10, 55 * mm), img("ss-double", W / 2 - 10, 55 * mm)],
                  [Paragraph("<b>SINGLE-STAGE SS REGULATOR</b> — CG-SS1S", CELL), Paragraph("<b>DOUBLE-STAGE SS REGULATOR</b> — CG-SS2S", CELL)]], colWidths=[W / 2] * 2)
    pics.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    s += [pics, Paragraph("Technical Specifications", H2)]
    same = lambda v: [v, v]
    rows = [["Regulator type", "Single-stage pressure reduction", "Double-stage pressure reduction"]] + [[k] + same(v) for k, v in [
        ("Body / wetted material*", "SS316 stainless steel"), ("Diaphragm**", "Diaphragm type; SS316 diaphragm"), ("Seal", "PTFE sealing"),
        ("Inlet filter", "100 micron"), ("Safety relief valve", "SS316; set pressure: 12 bar"), ("Inlet pressure gauge", "280 bar"),
        ("Maximum inlet pressure", "200 bar"), ("Outlet pressure gauge", "16 bar"), ("Maximum outlet pressure", "10 bar"),
        ("Inlet connection", "CGA / BS / DIN"), ("Outlet connection", '1/4" NPTF; 1/4" OD; 1/8" OD'), ("Maximum flow", "300 LPM @ 10 bar"),
        ("Regulator body diameter", "50 mm")]]
    s += [table([["", "CG-SS1S", "CG-SS2S"]] + rows, [W * 0.32, W * 0.34, W * 0.34]), Spacer(1, 4)]
    s += [Paragraph("Note: Gauge ranges, pressure limits and connection standards should be confirmed against the specific order configuration before supply.<br/>* Body / wetted material: Monel / Inconel / Electropolished SS available as required. ** Diaphragm: Hastelloy material available on request.", SMALL), PageBreak()]
    # Piston
    s += section("Single stage | Double stage", "High Pressure Piston Type Pressure Regulators")
    s += [Paragraph("For industrial, high purity &amp; specialty gas applications. Engineered for reliable pressure reduction from high-pressure gas cylinders, delivering stable outlet pressure, excellent leak integrity and long service life under demanding operating conditions.", BODY)]
    pics = Table([[img("piston-single", W / 2 - 10, 55 * mm), img("piston", W / 2 - 10, 55 * mm)]], colWidths=[W / 2] * 2)
    pics.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    s += [pics, Paragraph("Technical Specifications", H2)]
    s += [table([["Parameter", "Specification", "Parameter", "Specification"],
                 ["Regulator type", "Single Stage / Double Stage", "Operating temperature", "-30°C to +74°C"],
                 ["Body material", "SS316 / SS316L", "Leak rate", "Bubble tight"], ["Bonnet material", "SS316", "Seat material", "PTFE / PCTFE / PEEK"],
                 ["Sensing element", "Precision piston", "Flow capacity", "Depending on model"], ["Maximum inlet pressure", "Up to 400 bar", "Surface finish", "Precision machined"],
                 ["Outlet pressure ranges", "0–10, 0–25, 0–50, 0–100, 0–250, 0–400 bar", "Weight (approx.)", "2.0 to 4 kg"],
                 ["Ports (inlet / outlet)", '1/4" NPT(F)', "Cleaning", "Oxygen clean (optional)"], ["Gauge ports", '1/4" NPT(F)', "", ""]],
                [W * 0.22, W * 0.28, W * 0.22, W * 0.28])]
    s += [Paragraph("Available Options", H2), Paragraph("Rear entry &nbsp;|&nbsp; Side entry &nbsp;|&nbsp; Panel mount &nbsp;|&nbsp; Outlet valve &nbsp;|&nbsp; Relief valve &nbsp;|&nbsp; Pressure gauges &nbsp;|&nbsp; CGA / DIN / BSP connections &nbsp;|&nbsp; Custom configurations available", BODY), PageBreak()]
    # Sampling cylinders
    s += section("Sampling", "Double Ended Sampling Cylinders")
    pics = Table([[img("sampling-1", W / 2 - 10, 70 * mm), img("sampling-2", W / 2 - 10, 70 * mm)]], colWidths=[W / 2] * 2)
    pics.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    feats = bullets(["316 stainless steel construction", "Non-rotating stem needle valves (forged tee)", "High pressure design", "Leak tight performance",
                     "Electropolished internal surface (optional)", "Custom lengths &amp; volumes available", "Pressure tested", "Corrosion resistant"], SMALL)
    t = Table([[feats[:4], feats[4:]]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s += [pics, Paragraph("Features", H2), t, Paragraph("Available Capacities", H2),
          table([["50 mL", "75 mL", "150 mL", "300 mL", "500 mL", "1000 mL"]], [W / 6] * 6, header=True),
          Paragraph("Technical Specifications", H2),
          kv([["Material", "SS316 / SS316L"], ["Pressure rating", "Up to 5000 psi (depending on configuration)"], ["End connections", '1/4", 1/2", tube ends, NPT'],
              ["Volume", "50 mL to 1000 mL"], ["Surface finish", "Standard / Electropolished"], ["Temperature", "As per valve specification"], ["Testing", "Hydrostatic &amp; leak tested"]]),
          PageBreak()]
    # Back page
    s += [Spacer(1, 20 * mm), img(logo("manaj"), W * 0.6), Spacer(1, 14 * mm), Paragraph("Contact Us", ParagraphStyle("bc", parent=H1, alignment=1)), Spacer(1, 6)]
    cs = ParagraphStyle("cs", parent=BODY, alignment=1, fontSize=11, leading=16)
    s += [Paragraph("<b>Manaj Advanced Materials LLP</b>", cs),
          Paragraph("Shed No-1, Plot No-3, Gat No-409, Shenolikar Industrial Estate,<br/>Village Bhare, Tal-Mulshi, District-Pune-412115", cs), Spacer(1, 8),
          Paragraph("Phone / WhatsApp: +91 79771 54291", cs), Paragraph("Email: manish@manaj.in", cs), Spacer(1, 18 * mm),
          KeepTogether([img(logo("cergaz"), W * 0.4), Paragraph("CERGAZ is a brand of Manaj Advanced Materials LLP", ParagraphStyle("cb2", parent=SMALL, alignment=1))])]
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title="CERGAZ Brochure – Manaj Advanced Materials LLP", author="Manaj Advanced Materials LLP")
    doc.build(s, onFirstPage=cover, onLaterPages=footer)
    print("written", OUT)


if __name__ == "__main__":
    build()
