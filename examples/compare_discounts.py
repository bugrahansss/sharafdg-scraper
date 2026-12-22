"""Find products in the sitemap and compare their discounts.

    SCRAPEDO_TOKEN=... python examples/compare_discounts.py airpods
"""

import statistics
import sys

from sharafdg_scraper import SharafDGScraper

keywords = sys.argv[1:] or ["airpods"]
sdg = SharafDGScraper()
urls = sdg.find_products(keywords)
rows = sdg.products(u["url"] for u in urls[:20])
off = [r["discount_pct"] for r in rows if r["discount_pct"]]
print(f"{' '.join(keywords)}: {len(urls)} URLs in the sitemap, read {len(rows)}")
print(f"  {len(off)} discounted (median {statistics.median(off) if off else 0}% off)")
print(f"  {sum(r['seller_type'] == 'marketplace' for r in rows)} marketplace, {sum(r['availability'] == 'InStock' for r in rows)} in stock")
print(f"{sdg.requests} requests", file=sys.stderr)
