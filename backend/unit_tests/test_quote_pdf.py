from backend.quote_pdf import build_quote_pdf, inr


def test_quote_pdf_renders():
    quote = {
        "number": "MAM/Q/2026-27/0001",
        "date": "01-05-2026",
        "valid_until": "31-05-2026",
        "validity": "30 days from the date of quotation",
        "customer": {"name": "Test Customer", "company": "Test Company", "email": "test@example.com", "phone": ""},
        "items": [{"description": "Sample item", "hsn": "", "qty": 2, "unit": "Nos", "rate": 100}],
        "subtotal": 200, "gst_percent": 18, "gst_mode": "CGST+SGST", "gst_amount": 36, "total": 236,
    }
    assert build_quote_pdf(quote).startswith(b"%PDF")
    assert inr(123456.78) == "1,23,456.78"
