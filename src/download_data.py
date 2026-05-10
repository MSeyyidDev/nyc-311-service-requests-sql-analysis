"""Download NYC 311 Service Requests sample from the Socrata Open Data API.

The dataset is "311 Service Requests from 2020 to Present" hosted on NYC Open Data.
This script is idempotent: if the output file already exists and is non-empty, it
will not re-download unless --force is passed.

Usage:
    python src/download_data.py --limit 50000 --out data/raw/nyc_311_raw.csv
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import requests

API_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.csv"
DEFAULT_LIMIT = 50_000
DEFAULT_OUT = Path("data/raw/nyc_311_raw.csv")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
)
logger = logging.getLogger("download_data")


def download(limit: int, out_path: Path, force: bool = False, timeout: int = 120) -> Path:
    """Download a CSV slice of the 311 dataset to ``out_path``.

    Returns the path written to.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.exists() and out_path.stat().st_size > 0 and not force:
        logger.info("Output already exists at %s (skip; pass --force to overwrite)", out_path)
        return out_path

    params = {"$limit": str(limit), "$order": "created_date DESC"}
    logger.info("Requesting %s rows from %s ...", limit, API_URL)
    with requests.get(API_URL, params=params, stream=True, timeout=timeout) as resp:
        resp.raise_for_status()
        bytes_written = 0
        with out_path.open("wb") as fh:
            for chunk in resp.iter_content(chunk_size=64 * 1024):
                if chunk:
                    fh.write(chunk)
                    bytes_written += len(chunk)
                    if bytes_written % (1024 * 1024) < 64 * 1024:
                        logger.info("Downloaded ~%.1f MB", bytes_written / (1024 * 1024))
    logger.info("Done. Wrote %s (%.2f MB)", out_path, bytes_written / (1024 * 1024))
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="Number of rows to fetch.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output CSV path.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output.")
    args = parser.parse_args(argv)

    try:
        download(args.limit, args.out, force=args.force)
    except requests.RequestException as exc:
        logger.error("Network error while downloading: %s", exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
