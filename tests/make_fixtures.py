"""Build small fictional Sharaf DG pages for the parser tests (no real products, sellers or people)."""
import json
from pathlib import Path

OUT = Path(__file__).parent / "fixtures"


def product_page(price=750, original=1000, rating="4.5", reviews="12", availability="InStock", express="1", seller_type="marketplace"):
    product = {"item_id": "S000000001", "item_name": "Examplewerk Example Earbuds &amp; Case", "item_brand": "Examplewerk",
               "price": price, "original_price": original, "discount_pct": round(100 - price * 100 / original) if original else None,
               "currency": "AED", "seller_name": "Examplewerk Store", "item_category_l1": "Example Category",
               "item_category_l2": "Example Subcategory", "item_category_l3": None, "item_tags": ["exampletag"],
               "marketplace_offers_count": 2,
               "items": [{"item_id": "S000000001", "discount_amount": (original - price) if original else 0, "seller_type": seller_type}]}
    head = '<html><head><title>Examplewerk Example Earbuds</title><link rel="canonical" href="https://uae.sharafdg.com/product/examplewerk-example-earbuds/" /></head><body>'
    micro = (f'<div itemprop="aggregateRating"><span class="product-rating-count fw-600" itemprop="ratingValue">{rating}</span>'
             f'<span itemprop="reviewCount" class="fw-800"> {reviews} </span></div>'
             f'<meta itemprop="sku" content="S000000001" /><meta itemprop="price" content="{price}.00">'
             f'<link itemprop="availability" href="https://schema.org/{availability}" />'
             '<span itemprop="reviewCount"> {{total_review}} </span>')
    script = (f"<script>var express_delivery = \"{express}\"; var x = {{\"pay\":{{\"cod\":\"cash_on_delivery\"}},"
              f"\"product\":{json.dumps(product)}}};</script>")
    return head + "x" * 2000 + micro + script + "</body></html>"


SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
 <url>
  <loc>https://uae.sharafdg.com/product/examplewerk-example-earbuds/</loc>
  <lastmod>2026-12-01T04:00:00+00:00</lastmod>
 </url>
 <url>
  <loc>https://uae.sharafdg.com/product/examplewerk-example-earbuds-pro-case/</loc>
  <lastmod>2026-12-01T04:00:00+00:00</lastmod>
 </url>
 <url>
  <loc>https://uae.sharafdg.com/product/examplewerk-example-speaker/</loc>
  <lastmod>2026-12-01T04:00:00+00:00</lastmod>
 </url>
</urlset>
"""

BLOCKED = '<!DOCTYPE html><html><head><title>Just a moment...</title></head><body>cf-chl</body></html>'

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "product_page.html").write_text(product_page(), encoding="utf-8")
    (OUT / "product_no_discount.html").write_text(product_page(price=199, original=199, rating="", reviews="", availability="OutOfStock", express="no", seller_type="first_party"), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(SITEMAP, encoding="utf-8")
    (OUT / "blocked_page.html").write_text(BLOCKED, encoding="utf-8")
