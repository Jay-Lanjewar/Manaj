# Iteration 2: gas_mixture lead field (persist, admin get, CSV column) + brochure PDF static asset.
import requests
from test_leads_api import API, BASE_URL, CREATED, H, _lead, post_lead  # noqa: F401

GM = "Components: H2S: 25 ppm; TEST_Gas: 50 % LEL | Balance: N2 (Nitrogen) | Cylinder: 34 L disposable | Quantity: 3"


class TestGasMixture:
    def test_gas_mixture_persist_and_csv(self, tokens):
        r = post_lead(_lead(product_interest="Calibration Gas Standards", gas_mixture=GM))
        assert r.status_code == 200, r.text
        lid = r.json()["id"]
        g = requests.get(f"{API}/admin/leads/{lid}", headers=H(tokens["admin"]), timeout=20)
        if g.status_code == 404 or g.status_code == 405:
            lst = requests.get(f"{API}/admin/leads", headers=H(tokens["admin"]), timeout=20).json()
            items = lst["leads"]
            lead = next(x for x in items if x["id"] == lid)
        else:
            lead = g.json()
        assert lead["gas_mixture"] == GM
        c = requests.get(f"{API}/admin/leads/export", headers=H(tokens["admin"]), timeout=20)
        assert c.status_code == 200
        assert "Gas Mixture" in c.text.splitlines()[0]
        assert "H2S: 25 ppm" in c.text

    def test_gas_mixture_default_empty(self, tokens):
        r = post_lead(_lead(product_interest="Fixed Flow Regulators"))
        assert r.status_code == 200
        assert r.json().get("gas_mixture", "") == ""

    def test_gas_mixture_too_long(self):
        r = post_lead(_lead(gas_mixture="x" * 2001))
        assert r.status_code == 422


class TestBrochure:
    def test_pdf(self):
        r = requests.get(f"{BASE_URL}/CERGAZ-Brochure.pdf", timeout=20)
        assert r.status_code == 200
        assert "application/pdf" in r.headers.get("content-type", "")
        assert r.content[:4] == b"%PDF"
