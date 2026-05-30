"""Runtime configuration, loaded from environment / .env with CLI overrides."""

from __future__ import annotations

import os
from dataclasses import dataclass

try:  # python-dotenv is optional at runtime; load .env if present.
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv missing is fine
    pass

# A capable default. Override with ANTHROPIC_MODEL (e.g. claude-opus-4-8 for
# maximum extraction quality, or claude-haiku-4-5 to cut cost).
DEFAULT_MODEL = "claude-sonnet-4-6"


def _get(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


@dataclass
class Config:
    # --- Scraping ---
    anthropic_api_key: str = ""
    model: str = DEFAULT_MODEL
    city: str = "Medellín"
    year: int = 2026
    max_results: int = 25          # rough upper bound on camps to collect
    max_search_uses: int = 12      # web_search tool budget per run

    # --- Output: Google Sheets ---
    service_account_file: str = ""   # path to service-account JSON
    service_account_json: str = ""   # inline JSON (e.g. from a CI secret)
    sheet_id: str = ""               # spreadsheet key from its URL
    sheet_name: str = ""             # spreadsheet title (used if no sheet_id)
    worksheet_name: str = "Camps"

    # --- Output: CSV fallback ---
    csv_path: str = "out/medellin_summer_camps.csv"

    @classmethod
    def from_env(cls) -> "Config":
        year_raw = _get("CAMP_YEAR")
        return cls(
            anthropic_api_key=_get("ANTHROPIC_API_KEY"),
            model=_get("ANTHROPIC_MODEL", DEFAULT_MODEL),
            city=_get("CAMP_CITY", "Medellín"),
            year=int(year_raw) if year_raw.isdigit() else 2026,
            service_account_file=_get("GOOGLE_SERVICE_ACCOUNT_FILE"),
            service_account_json=_get("GOOGLE_SERVICE_ACCOUNT_JSON"),
            sheet_id=_get("GOOGLE_SHEET_ID"),
            sheet_name=_get("GOOGLE_SHEET_NAME"),
            worksheet_name=_get("GOOGLE_WORKSHEET_NAME", "Camps"),
            csv_path=_get("CSV_PATH", "out/medellin_summer_camps.csv"),
        )

    @property
    def has_google_creds(self) -> bool:
        return bool(
            (self.service_account_file or self.service_account_json)
            and (self.sheet_id or self.sheet_name)
        )
