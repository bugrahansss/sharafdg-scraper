"""Command line entry point.

    sharafdg-scraper find airpods -f csv -o airpods_urls.csv          # product URLs from the sitemap
    sharafdg-scraper products --find airpods --max 20 -f csv -o airpods.csv
    sharafdg-scraper products "https://uae.sharafdg.com/product/<slug>/" [URL ...]
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from typing import List, Optional

from . import __version__
from .client import TOKEN_ENV, ScrapeError, SharafDGScraper
from .parser import PRODUCT_FIELDS, SITEMAP_FIELDS, PageError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sharafdg-scraper", description="Scrape Sharaf DG UAE product data into JSON or CSV.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("find", help="Product URLs from the sitemap whose slug contains every keyword")
    f.add_argument("keywords", nargs="*")
    p = sub.add_parser("products", help="Product data from product pages")
    p.add_argument("refs", nargs="*", help="Product URLs or slugs")
    p.add_argument("-i", "--input", help="Text file with one URL per line")
    p.add_argument("--find", nargs="+", metavar="KEYWORD", help="Take the URLs from the sitemap instead")
    p.add_argument("--max", type=int, default=50, help="Most products to read (1 credit each)")
    for c in (f, p):
        c.add_argument("-t", "--token", help=f"Scrape.do API token (default: ${TOKEN_ENV})")
        c.add_argument("--delay", type=float, default=2.0, help="Seconds between requests")
        c.add_argument("-f", "--format", choices=("json", "csv"), default="json")
        c.add_argument("-o", "--output", help="Write to this file instead of stdout")
    return parser


def _write(rows, fields, fmt, stream) -> None:
    if fmt == "csv":
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("; ".join(map(str, v)) if isinstance(v, list) else v) for k, v in row.items()})
    else:
        json.dump(rows, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        scraper = SharafDGScraper(token=args.token, delay=args.delay)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    rows: List[dict] = []
    failures = 0
    try:
        if args.command == "find":
            rows, fields = scraper.find_products(args.keywords), SITEMAP_FIELDS
        else:
            fields = PRODUCT_FIELDS
            refs = list(args.refs)
            if args.input:
                with open(args.input, encoding="utf-8") as handle:
                    refs.extend(l.strip() for l in handle if l.strip() and not l.startswith("#"))
            if args.find:
                refs.extend(r["url"] for r in scraper.find_products(args.find))
            for ref in refs[: args.max]:
                try:
                    rows.append(scraper.product(ref))
                except (ScrapeError, PageError, ValueError) as exc:
                    failures += 1
                    print(f"{ref}: {exc}", file=sys.stderr)
    except (ScrapeError, PageError) as exc:
        print(exc, file=sys.stderr)
        return 1
    if args.output:
        with open(args.output, "w", newline="", encoding="utf-8") as handle:
            _write(rows, fields, args.format, handle)
    else:
        _write(rows, fields, args.format, sys.stdout)
    print(f"{len(rows)} rows, {scraper.requests} requests", file=sys.stderr)
    return 1 if failures and not rows else 0


if __name__ == "__main__":
    sys.exit(main())
