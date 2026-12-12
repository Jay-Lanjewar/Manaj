# Iter3 UI helper: inserts a TEST_ lead directly in Mongo (no email alert to the real owner) and prints its id; `del <id>` removes it and its quotes.
import sys, uuid
from datetime import datetime, timezone
from clerk_helpers import mongo

d = mongo()
if len(sys.argv) > 2 and sys.argv[1] == "del":
    lid = sys.argv[2]
    print("quotes", d.quotes.delete_many({"lead_id": lid}).deleted_count, "leads", d.leads.delete_many({"id": lid}).deleted_count)
else:
    lid = str(uuid.uuid4())
    d.leads.insert_one({"id": lid, "name": "TEST_Quote UI", "company": "TEST_Co", "email": "delivered@resend.dev", "phone": "",
                        "industry": "Oil & Gas", "product_interest": "Calibration Gas Standards",
                        "gas_mixture": "Components: H2S: 25 ppm | Balance: N2 (Nitrogen) | Cylinder: 58L disposable | Quantity: 5",
                        "message": "TEST_ quote ui", "source": "Chatbot", "status": "New", "notes": [],
                        "created_at": datetime.now(timezone.utc).isoformat()})
    print(lid)
