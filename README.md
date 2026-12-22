# sharafdg-scraper

[![PyPI](https://img.shields.io/pypi/v/sharafdg-scraper)](https://pypi.org/project/sharafdg-scraper/)
[![Python](https://img.shields.io/pypi/pyversions/sharafdg-scraper)](https://pypi.org/project/sharafdg-scraper/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Python scraper for [Sharaf DG UAE](https://uae.sharafdg.com), the electronics retailer. Two jobs:

- **Find products:** every product URL from the public sitemap (about 24,000), filtered by keywords in the URL slug, in one request.
- **Product data:** for each product page, the price in AED, original price, percent and amount off, availability, star rating and review count, SKU, brand, seller and seller type (first party or marketplace), number of marketplace offers, express delivery, category path and promotion tags.

Output as Python dicts, JSON or CSV.

```bash
pip install sharafdg-scraper
```

## Why a plain request fails

| Request | Result |
| --- | --- |
| `requests.get(...)` | 403, Cloudflare "Just a moment..." page |
| Scrape.do, default | 200, the full server-rendered page (about 0.6 MB for a product page) |

Pages are fetched through the [Scrape.do](https://scrape.do/?utm_source=github&utm_medium=readme&utm_campaign=sharafdg-scraper) API, 1 credit per page.

## Where the data is

- **Category and search pages are empty in the HTML.** Their product grids are filled in the browser from a search service, so the server-rendered page has templates (`{{price}}`) instead of products.
- **The sitemap has every product.** `https://uae.sharafdg.com/uae-sitemap.xml` lists about 24,000 product URLs in one 12 MB file; the slug (`/product/apple-airpods-pro-3-…/`) is enough to filter by brand or model.
- **Product pages are server-rendered.** A script holds a JSON object starting `"product":{"item_id":…}` with price, original price, `discount_pct`, brand, seller, categories and `marketplace_offers_count`; schema.org microdata adds `ratingValue`, `reviewCount` and `availability`.

## Quick start

```python
from sharafdg_scraper import SharafDGScraper

sdg = SharafDGScraper(token="YOUR_SCRAPEDO_TOKEN")  # or set SCRAPEDO_TOKEN

urls = sdg.find_products(["airpods"])               # sitemap, 1 request, cached
rows = sdg.products(u["url"] for u in urls[:10])    # 1 request per product
for r in rows:
    print(r["name"], r["price"], r["original_price"], r["discount_pct"], r["rating"], r["seller"])
```

### Command line

```bash
export SCRAPEDO_TOKEN=your_token

sharafdg-scraper find airpods -f csv -o airpods_urls.csv
sharafdg-scraper products --find airpods --max 20 -f csv -o airpods.csv
sharafdg-scraper products "https://uae.sharafdg.com/product/<slug>/" -f csv -o products.csv
```

### Output

Product row (from the fictional test page in [`tests/fixtures`](tests/fixtures/product_page.html)):

```json
{
  "sku": "S000000001",
  "name": "Examplewerk Example Earbuds & Case",
  "brand": "Examplewerk",
  "price": 750,
  "original_price": 1000,
  "discount_pct": 25,
  "discount_amount": 250,
  "currency": "AED",
  "availability": "InStock",
  "rating": 4.5,
  "review_count": 12,
  "seller": "Examplewerk Store",
  "seller_type": "marketplace",
  "offers_count": 2,
  "express_delivery": true,
  "category": "Example Category",
  "subcategory": "Example Subcategory",
  "url": "https://uae.sharafdg.com/product/examplewerk-example-earbuds/"
}
```

## Traps

- **Slugs match accessories too.** Keywords match the URL slug, so `iphone-17-pro-max` returns 177 URLs, and the first 20 are cases and lens protectors "for iPhone 17 Pro Max". Filter on `brand` or `category` after reading the pages.
- **`lastmod` is the sitemap's generation time,** the same for every URL; it does not tell you which products changed.
- **Many listings are marketplace offers.** `seller_type` is `first_party` for Sharaf DG's own stock and `marketplace` for third-party sellers; `offers_count` is the number of offers on the page.
- **Templates are not data.** The HTML contains `{{price}}` and `{{total_review}}` templates for the browser; the parser reads the filled values only.

## Using it responsibly

Sharaf DG's robots.txt allows product pages and the sitemap; the scraper waits 2 seconds between requests and reads product data only: no reviews, no customer details. Read Sharaf DG's terms before any commercial or large-scale use and keep volumes modest. This is not legal advice.

## Run it with Scrape.do

Every page is one Scrape.do call at 1 credit: no proxy pool, no Cloudflare check to work around, no browser to host. [Get 1000 free credits and start scraping with Scrape.do](https://dashboard.scrape.do/sign-up?utm_source=github&utm_medium=readme&utm_campaign=sharafdg-scraper).

Also: [Apify actor](https://apify.com/scrapedo/sharafdg-scraper) (no code) · [Hugging Face Space](https://huggingface.co/spaces/bugrahans/sharafdg-scraper) (demo).

## License

MIT
