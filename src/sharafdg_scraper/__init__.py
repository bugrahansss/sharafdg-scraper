"""Scrape Sharaf DG UAE product data (prices, discounts, ratings, availability, sellers) with Python."""

from .client import ScrapeError, SharafDGScraper
from .parser import PRODUCT_FIELDS, SITEMAP_FIELDS, SITEMAP_URL, PageError, parse_product, parse_sitemap, product_url

__version__ = "0.1.0"

__all__ = [
    "SharafDGScraper", "ScrapeError", "PageError", "PRODUCT_FIELDS", "SITEMAP_FIELDS", "SITEMAP_URL",
    "parse_product", "parse_sitemap", "product_url",
]
