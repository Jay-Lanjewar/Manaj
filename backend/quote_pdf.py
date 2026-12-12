"""Branded quotation PDF (reportlab) for Manaj Advanced Materials LLP."""
import io
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from xml.sax.saxutils import escape

ASSETS = Path(__file__).parent / "assets"
NAVY, GREEN, GREY = colors.HexColor("#12408E"), colors.HexColor("#5CB247"), colors.HexColor("#F1F5F9")
COMPANY = "Manaj Advanced Materials LLP"
ADDRESS = "Shed No-1, Plot No-3, Gat No-409, Shenolikar Industrial Estate, Village Bhare, Tal-Mulshi, District-Pune-412115"
CONTACT = "Phone / WhatsApp: +91 79771 54291  |  Email: manish@manaj.in"

S = ParagraphStyle("s", fontName="Helvetica", fontSize=8.5, leading=11.5)
SB = ParagraphStyle("sb", parent=S, fontName="Helvetica-Bold")
SH = ParagraphStyle("sh", parent=SB, textColor=colors.white)
SR = ParagraphStyle("sr", parent=S, alignment=2)
SRB = ParagraphStyle("srb", parent=SR, fontName="Helvetica-Bold")
TITLE = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=18, leading=24, textColor=NAVY, alignment=2)
H = ParagraphStyle("h", parent=SB, textColor=NAVY, fontSize=9.5, spaceBefore=6, spaceAfter=3)

ONES = "Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen".split()
TENS = "_ _ Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety".split()


def inr(x: float) -> str:
    whole, dec = f"{x:.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1])
        whole = f"{head},{tail}"
    return f"{whole}.{dec}"


def _words(n: int) -> str:
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " Hundred" + ("" if n % 100 == 0 else " " + _words(n % 100))
    for div, name in ((10**7, "Crore"), (10**5, "Lakh"), (1000, "Thousand")):
        if n >= div:
            return _words(n // div) + f" {name}" + ("" if n % div == 0 else " " + _words(n % div))
    return ""


def amount_words(x: float) -> str:
    rupees, paise = int(x), round((x - int(x)) * 100)
    out = f"Rupees {_words(rupees)}"
    if paise:
        out += f" and {_words(paise)} Paise"
    return out + " Only"


def _p(text, style=S):
    return Paragraph(escape(str(text or "")).replace("\n", "<br/>"), style)


def _logo(name: str, width: float) -> Image:
    from PIL import Image as PILImage
    path = ASSETS / name
    w, h = PILImage.open(path).size
    return Image(str(path), width=width, height=width * h / w)


def build_quote_pdf(q: dict) -> bytes:
    buf = io.BytesIO()
    W = A4[0] - 30 * mm
    s = []
    head = Table([[_logo("manaj-logo.jpg", 62 * mm),
                   [Paragraph("QUOTATION", TITLE), Spacer(1, 3), _p(f"No: {q['number']}", SRB), _p(f"Date: {q['date']}", SR),
                    _p(f"Valid until: {q['valid_until']}", SR)]]], colWidths=[W * 0.55, W * 0.45])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s += [head, Spacer(1, 4)]
    bar = Table([[_p(f"{COMPANY}  |  {ADDRESS}", ParagraphStyle("w", parent=S, textColor=colors.white, fontSize=7.5))]], colWidths=[W])
    bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LINEBELOW", (0, 0), (-1, -1), 2, GREEN)]))
    s += [bar, Spacer(1, 8)]
    c = q["customer"]
    to = [_p("Quotation for", H), _p(c.get("name"), SB), _p(c.get("company")), _p(c.get("email")), _p(c.get("phone"))]
    frm = [_p("From", H), _p(COMPANY, SB), _p(CONTACT)]
    if q.get("gstin"):
        frm.append(_p(f"GSTIN: {q['gstin']}"))
    if q.get("reference"):
        frm.append(_p(f"Your reference: {q['reference']}"))
    t = Table([[to, frm]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, -1), GREY), ("LEFTPADDING", (0, 0), (-1, -1), 8)]))
    s += [t, Spacer(1, 10)]

    rows = [[_p(h, SH) for h in ["#", "Description", "HSN/SAC", "Qty", "Unit", "Rate (INR)", "Amount (INR)"]]]
    for i, it in enumerate(q["items"], 1):
        rows.append([_p(i), _p(it["description"]), _p(it.get("hsn")), _p(f"{it['qty']:g}", SR), _p(it.get("unit")),
                     _p(inr(it["rate"]), SR), _p(inr(it["qty"] * it["rate"]), SR)])
    items = Table(rows, colWidths=[W * 0.05, W * 0.39, W * 0.1, W * 0.08, W * 0.08, W * 0.14, W * 0.16], repeatRows=1)
    items.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                               ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s += [items]

    tot = [["Sub-total", inr(q["subtotal"])]]
    g = q["gst_percent"]
    if q["gst_mode"] == "IGST":
        tot.append([f"IGST @ {g:g}%", inr(q["gst_amount"])])
    else:
        cgst = round(q["gst_amount"] / 2, 2)
        tot += [[f"CGST @ {g / 2:g}%", inr(cgst)], [f"SGST @ {g / 2:g}%", inr(q["gst_amount"] - cgst)]]
    tot.append(["Grand Total (INR)", inr(q["total"])])
    tt = Table([[_p(a, SRB if i == len(tot) - 1 else SR), _p(b, SRB if i == len(tot) - 1 else SR)] for i, (a, b) in enumerate(tot)],
               colWidths=[W * 0.2, W * 0.16])
    tt.setStyle(TableStyle([("LINEABOVE", (0, -1), (-1, -1), 1, NAVY), ("BACKGROUND", (0, -1), (-1, -1), GREY)]))
    wrap = Table([["", tt]], colWidths=[W * 0.64, W * 0.36])
    wrap.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    s += [wrap, Spacer(1, 4), _p(f"Amount in words: {amount_words(q['total'])}", SB), Spacer(1, 8)]

    terms = [("Validity", q.get("validity")), ("Payment terms", q.get("payment_terms")), ("Delivery", q.get("delivery_terms"))]
    s += [_p("Terms & Conditions", H)]
    tt2 = Table([[_p(k, SB), _p(v)] for k, v in terms if v], colWidths=[W * 0.2, W * 0.8])
    tt2.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#E2E8F0"))]))
    s += [tt2]
    if q.get("notes"):
        s += [_p("Notes", H), _p(q["notes"])]
    s += [Spacer(1, 18)]
    sign = Table([[[_logo("cergaz-logo.jpg", 32 * mm), _p("CERGAZ is a brand of Manaj Advanced Materials LLP", ParagraphStyle("x", parent=S, fontSize=7))],
                   [_p(f"For {COMPANY}", SRB), Spacer(1, 26), _p("Authorised Signatory", SR)]]], colWidths=[W / 2, W / 2])
    sign.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
    s += [sign]

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, A4[0], 9 * mm, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica", 7)
        canvas.drawString(15 * mm, 3.3 * mm, f"{COMPANY}  |  Precision Engineered. Safety Assured.")
        canvas.drawRightString(A4[0] - 15 * mm, 3.3 * mm, f"{q['number']}  |  Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=12 * mm, bottomMargin=15 * mm,
                            title=f"Quotation {q['number']}", author=COMPANY)
    doc.build(s, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
