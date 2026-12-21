from backend.quote_math import calculate_totals


def test_quote_totals():
    items = [{"qty": 5, "rate": 4500.5}, {"qty": 2, "rate": 1250}]
    assert calculate_totals(items, 18) == (25002.5, 4500.45, 29502.95)
