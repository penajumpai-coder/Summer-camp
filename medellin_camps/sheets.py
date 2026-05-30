"""Write camps to a Google Sheet, falling back to a local CSV.

Google auth uses a service account. Create one in Google Cloud, enable the
Google Sheets API, download the JSON key, and share the target spreadsheet
with the service account's client_email (Editor). See README for steps.
"""

from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass

from .config import Config
from .models import HEADERS, Camp

GOOGLE_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


@dataclass
class WriteResult:
    target: str          # "google_sheets" or "csv"
    location: str        # sheet URL or CSV path
    rows_written: int


def write_camps(camps: list[Camp], config: Config, *, verbose: bool = True) -> WriteResult:
    """Write to Google Sheets when credentials are configured, else CSV."""
    if config.has_google_creds:
        try:
            result = _write_google_sheet(camps, config)
            if verbose:
                print(f"Wrote {result.rows_written} camps to Google Sheet: "
                      f"{result.location}")
            return result
        except Exception as exc:  # noqa: BLE001 - degrade gracefully to CSV
            if verbose:
                print(f"Google Sheets write failed ({exc}); falling back to CSV.")

    result = write_csv(camps, config.csv_path)
    if verbose:
        print(f"Wrote {result.rows_written} camps to CSV: {result.location}")
    return result


def write_csv(camps: list[Camp], path: str) -> WriteResult:
    """Write all camps to a UTF-8 CSV (creating parent dirs as needed)."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(HEADERS)
        for camp in camps:
            writer.writerow(camp.to_row())
    return WriteResult("csv", os.path.abspath(path), len(camps))


def _load_credentials(config: Config):
    from google.oauth2.service_account import Credentials

    if config.service_account_json:
        info = json.loads(config.service_account_json)
        return Credentials.from_service_account_info(info, scopes=GOOGLE_SCOPES)
    if config.service_account_file:
        return Credentials.from_service_account_file(
            config.service_account_file, scopes=GOOGLE_SCOPES
        )
    raise RuntimeError("No Google service-account credentials configured.")


def _open_spreadsheet(client, config: Config):
    if config.sheet_id:
        return client.open_by_key(config.sheet_id)
    if config.sheet_name:
        try:
            return client.open(config.sheet_name)
        except Exception:
            # Create it if the service account is allowed to.
            return client.create(config.sheet_name)
    raise RuntimeError("Set GOOGLE_SHEET_ID or GOOGLE_SHEET_NAME.")


def _write_google_sheet(camps: list[Camp], config: Config) -> WriteResult:
    import gspread

    creds = _load_credentials(config)
    client = gspread.authorize(creds)
    spreadsheet = _open_spreadsheet(client, config)

    # Get or create the worksheet.
    try:
        worksheet = spreadsheet.worksheet(config.worksheet_name)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(
            title=config.worksheet_name,
            rows=max(len(camps) + 10, 50),
            cols=len(HEADERS),
        )

    # Idempotent: clear and rewrite header + all rows in one batch update.
    worksheet.clear()
    rows = [HEADERS] + [camp.to_row() for camp in camps]
    worksheet.update(
        range_name=f"A1:{_col_letter(len(HEADERS))}{len(rows)}",
        values=rows,
        value_input_option="USER_ENTERED",
    )
    # Best-effort: bold the header row.
    try:
        worksheet.format(f"A1:{_col_letter(len(HEADERS))}1",
                         {"textFormat": {"bold": True}})
    except Exception:  # noqa: BLE001 - cosmetic only
        pass

    return WriteResult("google_sheets", spreadsheet.url, len(camps))


def _col_letter(n: int) -> str:
    """1 -> A, 26 -> Z, 27 -> AA ..."""
    letters = ""
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters = chr(65 + rem) + letters
    return letters
