from pathlib import Path

import pytest

from sharafdg_scraper import PageError, parse_product, parse_sitemap, product_url

F = Path(__file__).parent / "fixtures"


def read(name):
    return (F / name).read_text(encoding="utf-8")


def test_product():
    p = parse_product(read("product_page.html"))
    assert p["sku"] == "S000000001" and p["name"] == "Examplewerk Example Earbuds & Case" and p["brand"] == "Examplewerk"
    assert p["price"] == 750 and p["original_price"] == 1000 and p["discount_pct"] == 25 and p["discount_amount"] == 250
    assert p["rating"] == 4.5 and p["review_count"] == 12 and p["availability"] == "InStock"
    assert p["seller"] == "Examplewerk Store" and p["seller_type"] == "marketplace" and p["offers_count"] == 2
    assert p["express_delivery"] is True and p["category"] == "Example Category" and p["subcategory"] == "Example Subcategory"
    assert p["url"] == "https://uae.sharafdg.com/product/examplewerk-example-earbuds/"


def test_product_without_discount_or_rating():
    p = parse_product(read("product_no_discount.html"))
    assert p["original_price"] is None and p["discount_pct"] is None and p["discount_amount"] is None
    assert p["rating"] is None and p["review_count"] is None
    assert p["availability"] == "OutOfStock" and p["express_delivery"] is False and p["seller_type"] == "first_party"


def test_sitemap():
    xml = read("sitemap.xml")
    assert len(parse_sitemap(xml)) == 3
    rows = parse_sitemap(xml, ["earbuds"])
    assert [r["slug"] for r in rows] == ["examplewerk-example-earbuds", "examplewerk-example-earbuds-pro-case"]
    assert [r["slug"] for r in parse_sitemap(xml, ["earbuds", "pro case"])] == ["examplewerk-example-earbuds-pro-case"]
    assert rows[0]["lastmod"] == "2026-12-01T04:00:00+00:00"


def test_blocked():
    with pytest.raises(PageError):
        parse_product(read("blocked_page.html"))
    with pytest.raises(PageError):
        parse_sitemap(read("blocked_page.html"))


def test_urls():
    assert product_url("https://uae.sharafdg.com/product/x-y/?promo=1&snrai_id=2") == "https://uae.sharafdg.com/product/x-y/"
    assert product_url("https://uae.sharafdg.com/ar/product/x-y/") == "https://uae.sharafdg.com/product/x-y/"
    assert product_url("x-y") == "https://uae.sharafdg.com/product/x-y/"
    for bad in ["https://www.example.com/product/x/", "https://uae.sharafdg.com/c/computing/", ""]:
        with pytest.raises(ValueError):
            product_url(bad)
