"""Download Chicago "Crimes - 2001 to Present" records for 2017-2024.

Source: City of Chicago Data Portal, dataset ijzp-q8t2
https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2
Accessed: 15 December 2026.

Run from the project root:  python scripts/download_data.py
Writes one CSV per year to data/raw/ (relative paths only).
The redundant "location" column (lat/lon text) is dropped; latitude and
longitude are kept as separate columns.
"""
from pathlib import Path
import time
import urllib.parse
import urllib.request

BASE_URL = "https://data.cityofchicago.org/resource/ijzp-q8t2.csv"
COLUMNS = [
    "id", "case_number", "date", "block", "iucr", "primary_type",
    "description", "location_description", "arrest", "domestic", "beat",
    "district", "ward", "community_area", "fbi_code", "x_coordinate",
    "y_coordinate", "year", "updated_on", "latitude", "longitude",
]
YEARS = range(2017, 2025)
OUT_DIR = Path("data") / "raw"


def fetch(year: int) -> bytes:
    params = {
        "$select": ", ".join(COLUMNS),
        "$where": f"year = {year}",
        "$order": "id",
        "$limit": "400000",  # every year has < 300k rows
    }
    url = BASE_URL + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=600) as resp:
                return resp.read()
        except Exception as exc:  # network hiccup -> retry with backoff
            wait = 2 ** (attempt + 2)
            print(f"  {year}: attempt {attempt + 1} failed ({exc}); retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"Download failed for {year}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        out = OUT_DIR / f"crimes_{year}.csv"
        if out.exists():
            print(f"{year}: already present, skipping")
            continue
        data = fetch(year)
        out.write_bytes(data)
        print(f"{year}: {data.count(b'\n') - 1:,} rows -> {out}")


if __name__ == "__main__":
    main()
