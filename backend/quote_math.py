"""Quotation totals using the existing application rounding rules."""


def calculate_totals(items: list[dict], gst_percent: float) -> tuple[float, float, float]:
    subtotal = round(sum(item["qty"] * item["rate"] for item in items), 2)
    gst_amount = round(subtotal * gst_percent / 100, 2)
    return subtotal, gst_amount, round(subtotal + gst_amount, 2)
