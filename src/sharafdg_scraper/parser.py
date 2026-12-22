"""Parse Sharaf DG UAE (uae.sharafdg.com) product pages and its product sitemap.

Category and search listings are filled in by JavaScript in the browser, so this package finds
products through the public sitemap (uae-sitemap.xml, every product URL) and reads each product
page, which is server-rendered: a JSON object with "product": {"item_id": ...} (price, original
price, discount, brand, seller, categories, marketplace offers) plus schema.org microdata
(rating, review count, availability, SKU). Product data only: no review texts, no people.
"""

from __future__ import annotations

import html as _html
import json
import re
from typing import Dict, Iterable, List, Optional
from urllib.parse import urlsplit

BASE = "https://uae.sharafdg.com"
SITEMAP_URL = f"{BASE}/uae-sitemap.xml"

PRODUCT_FIELDS = [
    "sku", "name", "brand", "price", "original_price", "discount_pct", "discount_amount", "currency",
    "availability", "rating", "review_count", "seller", "seller_type", "offers_count", "express_delivery",
    "category", "subcategory", "tags", "url",
]
SITEMAP_FIELDS = ["url", "slug", "lastmod"]

BLOCKED_MARKERS = ("Just a moment...", "cf-chl", "Attention Required", "Access denied")


class PageError(ValueError):
    """The page is not the expected Sharaf DG page (blocked, missing or changed)."""


def _check(page: str) -> None:
    head = page[:20000]
    if any(m in head for m in BLOCKED_MARKERS) and "item_id" not in page:
        raise PageError("Blocked page (Cloudflare check) instead of Sharaf DG content")


def product_url(ref: str) -> str:
    """Canonical product URL from a URL (promo and tracking parameters dropped) or a product slug."""
    text = str(ref).strip()
    if not text:
        raise ValueError("Empty product reference")
    if "://" not in text and "/" not in text.strip("/"):
        return f"{BASE}/product/{text.strip('/')}/"
    parts = urlsplit(text if "://" in text else "https://" + text.lstrip("/"))
    if parts.netloc and parts.netloc != "uae.sharafdg.com":
        raise ValueError(f"Not a uae.sharafdg.com URL: {ref}")
    m = re.match(r"^/(?:ar/)?product/([^/]+)/?$", parts.path)
    if not m:
        raise ValueError(f"Not a Sharaf DG product URL: {ref}")
    return f"{BASE}/product/{m.group(1)}/"


def parse_sitemap(xml: str, keywords: Optional[Iterable[str]] = None) -> List[Dict]:
    """Product URLs from the sitemap; with keywords, only URLs whose slug contains all of them."""
    if "<urlset" not in xml[:5000]:
        raise PageError("Not a sitemap (no <urlset>)")
    words = [w.strip().lower().replace(" ", "-") for w in (keywords or []) if w and w.strip()]
    rows = []
    for block in re.finditer(r"<url>\s*<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]+)</lastmod>)?", xml):
        url = _html.unescape(block.group(1)).strip()
        m = re.match(r"^https://uae\.sharafdg\.com/product/([^/]+)/?$", url)
        if not m:
            continue
        slug = m.group(1)
        if words and not all(w in slug for w in words):
            continue
        rows.append({"url": url, "slug": slug, "lastmod": block.group(2)})
    return rows


def _num(value) -> Optional[float]:
    try:
        n = float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return int(n) if n.is_integer() else round(n, 2)


def _product_json(page: str) -> Dict:
    at = page.find('"product":{"item_id"')
    if at < 0:
        raise PageError("No product data in the page (missing product or changed layout)")
    data, _ = json.JSONDecoder().raw_decode(page, at + len('"product":'))
    return data


def _itemprop(page: str, name: str) -> Optional[str]:
    m = re.search(r'itemprop="' + name + r'"[^>]*?(?:content|href)="([^"{}]*)"', page)
    if m:
        return m.group(1).strip()
    m = re.search(r'itemprop="' + name + r'"[^>]*>\s*([^<{}]+?)\s*<', page)
    return m.group(1).strip() if m else None


def parse_product(page: str) -> Dict:
    """One product page: price, original price, discount, availability, rating, seller, categories."""
    _check(page)
    p = _product_json(page)
    item = (p.get("items") or [{}])[0]
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', page)
    express_vals = re.findall(r"var express_delivery\s*=\s*['\"]([^'\"]*)['\"]", page)
    availability = _itemprop(page, "availability")
    price = _num(p.get("price"))
    original = _num(p.get("original_price"))
    return {
        "sku": p.get("item_id") or _itemprop(page, "sku"),
        "name": _html.unescape(p.get("item_name") or "").strip(),
        "brand": p.get("item_brand") or None,
        "price": price,
        "original_price": original if original and price is not None and original > price else None,
        "discount_pct": p.get("discount_pct") or None,
        "discount_amount": _num(item.get("discount_amount")) or None,
        "currency": p.get("currency") or "AED",
        "availability": availability.rsplit("/", 1)[-1] if availability else None,
        "rating": _num(_itemprop(page, "ratingValue")),
        "review_count": int(_num(_itemprop(page, "reviewCount")) or 0) or None,
        "seller": p.get("seller_name") or None,
        "seller_type": item.get("seller_type") or None,
        "offers_count": p.get("marketplace_offers_count"),
        "express_delivery": any(v in ("1", "yes") for v in express_vals),
        "category": p.get("item_category_l1"),
        "subcategory": " > ".join(c for c in (p.get(f"item_category_l{i}") for i in range(2, 6)) if c) or None,
        "tags": p.get("item_tags") or [],
        "url": canonical.group(1) if canonical else None,
    }
