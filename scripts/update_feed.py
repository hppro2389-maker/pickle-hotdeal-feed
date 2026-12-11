import json
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
FEED = ROOT / "feed.json"
AFFILIATE = ROOT / "affiliate.json"

KST = timezone(timedelta(hours=9))

with FEED.open(encoding="utf-8") as f:
    feed = json.load(f)

with AFFILIATE.open(encoding="utf-8") as f:
    affiliate = json.load(f)

before = json.dumps(feed, sort_keys=True, ensure_ascii=False)

links = affiliate.get("links", {})
quick_links = []

for key, item in links.items():
    url = item.get("affiliateUrl", "")

    if not affiliate.get("affiliate", {}).get("enabled"):
        continue

    if not item.get("enabled", False):
        continue

    if not url.startswith("https://link.coupang.com/"):
        continue

    quick_links.append({
        "id": key,
        "title": item.get("title", key),
        "affiliateKey": key,
        "affiliateUrl": url,
        "enabled": True
    })

feed["quickLinks"] = quick_links

products = feed.get("products", [])
unique_products = {}

for product in products:
    product_id = str(product.get("productId", ""))

    if not product_id:
        continue

    unique_products[product_id] = product

feed["products"] = list(unique_products.values())

active = [
    p for p in feed["products"]
    if p.get("status") == "active"
]

feed["statistics"]["totalDeals"] = len(active)
feed["statistics"]["expiredDeals"] = sum(
    p.get("status") == "expired"
    for p in feed["products"]
)

feed["status"] = "active"
feed["disclosure"] = affiliate["affiliate"]["disclosure"]

after = json.dumps(feed, sort_keys=True, ensure_ascii=False)

if before != after:
    feed["updatedAt"] = datetime.now(KST).isoformat(
        timespec="seconds"
    )

    FEED.write_text(
        json.dumps(feed, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print("Feed updated successfully")
else:
    print("No changes detected")

print(f"Active deals: {len(active)}")
print(f"Affiliate quick links: {len(quick_links)}")
