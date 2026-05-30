"""Command-line entry point: scrape camps and write them out.

Usage:
    python -m medellin_camps                 # scrape + write (Sheets or CSV)
    python -m medellin_camps --city Bogotá --year 2026
    python -m medellin_camps --output csv --csv-path out/camps.csv
    python -m medellin_camps --seed          # load the bundled sample instead
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from .config import Config
from .models import HEADERS, Camp
from .sheets import write_camps, write_csv

SEED_CSV = Path(__file__).resolve().parent.parent / "data" / "medellin_summer_camps_2026.csv"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="medellin_camps",
        description="Scrape summer camps in Medellín and write them to a "
                    "Google Sheet (with CSV fallback).",
    )
    p.add_argument("--city", help="City to search (default from env / Medellín)")
    p.add_argument("--year", type=int, help="Year to search (default 2026)")
    p.add_argument("--model", help="Anthropic model id override")
    p.add_argument("--max-results", type=int, help="Max camps to collect")
    p.add_argument(
        "--output",
        choices=["auto", "sheets", "csv"],
        default="auto",
        help="Where to write. 'auto' uses Sheets if creds exist, else CSV.",
    )
    p.add_argument("--csv-path", help="CSV output path (for csv / fallback)")
    p.add_argument(
        "--seed",
        action="store_true",
        help="Skip scraping; load the bundled sample dataset and write it out.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Scrape and print results without writing anywhere.",
    )
    return p.parse_args(argv)


def load_seed() -> list[Camp]:
    if not SEED_CSV.exists():
        raise FileNotFoundError(f"Seed dataset not found at {SEED_CSV}")
    with open(SEED_CSV, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        # Map sheet headers back onto Camp attributes via COLUMNS order.
        from .models import COLUMNS

        header_to_attr = {header: attr for attr, header in COLUMNS}
        camps: list[Camp] = []
        for raw in reader:
            data = {header_to_attr[h]: v for h, v in raw.items() if h in header_to_attr}
            camps.append(Camp.from_dict(data))
    return camps


def apply_overrides(config: Config, args: argparse.Namespace) -> Config:
    if args.city:
        config.city = args.city
    if args.year:
        config.year = args.year
    if args.model:
        config.model = args.model
    if args.max_results:
        config.max_results = args.max_results
    if args.csv_path:
        config.csv_path = args.csv_path
    return config


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = apply_overrides(Config.from_env(), args)

    if args.seed:
        print(f"Loading bundled sample dataset ({SEED_CSV.name})...")
        camps = load_seed()
    else:
        from .scraper import scrape_camps  # local import: SDK only needed here

        try:
            camps = scrape_camps(config)
        except Exception as exc:  # noqa: BLE001
            print(f"Scrape failed: {exc}", file=sys.stderr)
            return 1

    if not camps:
        print("No camps found — nothing to write.", file=sys.stderr)
        return 1

    print(f"\nCollected {len(camps)} camps:")
    for c in camps:
        print(f"  • [{c.category}] {c.name} — {c.age_range or 'ages n/a'} — "
              f"{c.location or 'location n/a'}")

    if args.dry_run:
        print("\n--dry-run: not writing output.")
        return 0

    if args.output == "csv":
        write_csv(camps, config.csv_path)
        print(f"\nWrote {len(camps)} camps to CSV: {Path(config.csv_path).resolve()}")
    else:
        if args.output == "sheets" and not config.has_google_creds:
            print("--output sheets requested but Google credentials are not "
                  "configured. See README. Falling back to CSV.", file=sys.stderr)
        write_camps(camps, config)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
