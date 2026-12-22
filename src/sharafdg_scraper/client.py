"""Fetch Sharaf DG UAE pages through the Scrape.do API.

uae.sharafdg.com sits behind Cloudflare: a plain request gets a 403 "Just a moment..." page.
Through Scrape.do the server-rendered page comes back for 1 credit. Listings are rendered in
the browser, so products are found through the sitemap (one request, every product URL) and
read from their product pages. robots.txt sets no crawl delay; this client waits 2 seconds.
"""

from __future__ import annotations

import os
import time
from typing import Dict, Iterable, Iterator, List, Optional

import requests

from .parser import SITEMAP_URL, PageError, parse_product, parse_sitemap, product_url

API_URL = "https://api.scrape.do/"
TOKEN_ENV = "SCRAPEDO_TOKEN"


class ScrapeError(RuntimeError):
    """Raised when a page cannot be fetched."""

    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class SharafDGScraper:
    """Product data from uae.sharafdg.com.

    >>> sdg = SharafDGScraper(token="YOUR_SCRAPEDO_TOKEN")
    >>> urls = sdg.find_products(["airpods"])          # from the sitemap, 1 request
    >>> rows = sdg.products(u["url"] for u in urls[:10])
    """

    def __init__(self, token: Optional[str] = None, delay: float = 2.0, timeout: float = 180.0,
                 retries: int = 3, session: Optional[requests.Session] = None):
        self.token = token or os.environ.get(TOKEN_ENV, "")
        if not self.token:
            raise ValueError(f"A Scrape.do API token is required. Pass token=... or set {TOKEN_ENV}.")
        self.delay = max(0.0, delay)
        self.timeout = timeout
        self.retries = max(0, retries)
        self.session = session or requests.Session()
        self.requests = 0
        self._last = 0.0
        self._sitemap: Optional[str] = None

    def fetch(self, url: str) -> str:
        """HTML of ``url`` through Scrape.do. Anything but a 200 is an error."""
        params = {"token": self.token, "url": url}
        last_error: Optional[ScrapeError] = None
        for attempt in range(self.retries + 1):
            wait = self.delay - (time.monotonic() - self._last)
            if self._last and wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.requests += 1
            try:
                response = self.session.get(API_URL, params=params, timeout=self.timeout)
            except requests.RequestException as exc:
                last_error = ScrapeError(f"Request failed: {exc}")
            else:
                if response.status_code == 200 and response.content:
                    return response.content.decode("utf-8", errors="replace")
                last_error = ScrapeError(f"Request failed with status {response.status_code}", response.status_code)
                if 400 <= response.status_code < 500 and response.status_code != 429:
                    break
            if attempt < self.retries:
                time.sleep(2 * (attempt + 1))
        assert last_error is not None
        raise last_error

    def find_products(self, keywords: Optional[Iterable[str]] = None, refresh: bool = False) -> List[Dict]:
        """Product URLs from the sitemap whose slug contains every keyword (all products without keywords).

        The sitemap (about 12 MB, every product) is fetched once per scraper and cached.
        """
        if self._sitemap is None or refresh:
            self._sitemap = self.fetch(SITEMAP_URL)
        return parse_sitemap(self._sitemap, keywords)

    def product(self, ref: str) -> Dict:
        """One product page: price, original price, discount, rating, availability, seller."""
        url = product_url(ref)
        last: Optional[Exception] = None
        for _ in range(2):  # a rare challenge page slips through; one retry
            try:
                return parse_product(self.fetch(url))
            except PageError as exc:
                last = exc
        raise last

    def iter_products(self, refs: Iterable[str]) -> Iterator[Dict]:
        for ref in refs:
            yield self.product(ref)

    def products(self, refs: Iterable[str]) -> List[Dict]:
        return list(self.iter_products(refs))
