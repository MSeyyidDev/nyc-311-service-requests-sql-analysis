"""Hand-rolled validation rules for the cleaned 311 dataset.

Each rule returns a dict with: ``rule``, ``severity``, ``count``, ``description``.
``run_all`` returns a list of every issue found.

This module is deliberately dependency-light (only pandas) so it can run in CI
without pulling Pandera or Great Expectations.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from .clean_data import VALID_BOROUGHS

# NYC bounding box (rough): https://en.wikipedia.org/wiki/Geography_of_New_York_City
NYC_LAT_MIN, NYC_LAT_MAX = 40.40, 40.95
NYC_LON_MIN, NYC_LON_MAX = -74.27, -73.68

VALID_STATUSES: frozenset[str] = frozenset(
    {"Open", "Closed", "Pending", "In Progress", "Assigned", "Started", "Resolved", "Draft"}
)


def _issue(rule: str, severity: str, count: int, description: str) -> dict[str, Any]:
    return {"rule": rule, "severity": severity, "count": int(count), "description": description}


def check_closed_before_created(df: pd.DataFrame) -> dict[str, Any]:
    if "created_date" not in df.columns or "closed_date" not in df.columns:
        return _issue("closed_before_created", "info", 0, "columns missing; skipped")
    mask = df["closed_date"].notna() & df["created_date"].notna() & (
        df["closed_date"] < df["created_date"]
    )
    return _issue(
        "closed_before_created",
        "high",
        int(mask.sum()),
        "Rows where closed_date precedes created_date.",
    )


def check_invalid_borough(df: pd.DataFrame) -> dict[str, Any]:
    if "borough" not in df.columns:
        return _issue("invalid_borough", "info", 0, "column missing; skipped")
    mask = df["borough"].notna() & ~df["borough"].isin(VALID_BOROUGHS)
    return _issue(
        "invalid_borough",
        "medium",
        int(mask.sum()),
        f"Rows with borough not in {sorted(VALID_BOROUGHS)}.",
    )


def check_future_dated(df: pd.DataFrame, now: pd.Timestamp | None = None) -> dict[str, Any]:
    if "created_date" not in df.columns:
        return _issue("future_dated", "info", 0, "column missing; skipped")
    if now is None:
        now = pd.Timestamp.now()
    mask = df["created_date"].notna() & (df["created_date"] > now)
    return _issue(
        "future_dated",
        "high",
        int(mask.sum()),
        "Rows where created_date is in the future.",
    )


def check_invalid_status(df: pd.DataFrame) -> dict[str, Any]:
    if "status" not in df.columns:
        return _issue("invalid_status", "info", 0, "column missing; skipped")
    mask = df["status"].notna() & ~df["status"].isin(VALID_STATUSES)
    return _issue(
        "invalid_status",
        "medium",
        int(mask.sum()),
        f"Rows with status not in {sorted(VALID_STATUSES)}.",
    )


def check_resolution_outliers(df: pd.DataFrame) -> dict[str, Any]:
    if "resolution_hours" not in df.columns:
        return _issue("resolution_outliers", "info", 0, "column missing; skipped")
    mask = df["resolution_hours"].notna() & (
        (df["resolution_hours"] < 0) | (df["resolution_hours"] > 365 * 24)
    )
    return _issue(
        "resolution_outliers",
        "medium",
        int(mask.sum()),
        "Rows with negative resolution_hours or >365 days.",
    )


def check_duplicate_unique_keys(df: pd.DataFrame) -> dict[str, Any]:
    if "unique_key" not in df.columns:
        return _issue("duplicate_unique_keys", "info", 0, "column missing; skipped")
    dup = df["unique_key"].duplicated(keep=False)
    return _issue(
        "duplicate_unique_keys",
        "high",
        int(dup.sum()),
        "Rows where unique_key is not unique.",
    )


def check_geo_outliers(df: pd.DataFrame) -> dict[str, Any]:
    if "latitude" not in df.columns or "longitude" not in df.columns:
        return _issue("geo_outliers", "info", 0, "columns missing; skipped")
    lat = pd.to_numeric(df["latitude"], errors="coerce")
    lon = pd.to_numeric(df["longitude"], errors="coerce")
    valid = lat.notna() & lon.notna()
    out_of_box = valid & (
        (lat < NYC_LAT_MIN) | (lat > NYC_LAT_MAX) | (lon < NYC_LON_MIN) | (lon > NYC_LON_MAX)
    )
    return _issue(
        "geo_outliers",
        "medium",
        int(out_of_box.sum()),
        f"Rows with lat/lon outside NYC bounding box "
        f"({NYC_LAT_MIN}..{NYC_LAT_MAX}, {NYC_LON_MIN}..{NYC_LON_MAX}).",
    )


def run_all(df: pd.DataFrame, now: pd.Timestamp | None = None) -> list[dict[str, Any]]:
    """Run every validation rule and return list of issue dicts."""
    return [
        check_closed_before_created(df),
        check_invalid_borough(df),
        check_future_dated(df, now=now),
        check_invalid_status(df),
        check_resolution_outliers(df),
        check_duplicate_unique_keys(df),
        check_geo_outliers(df),
    ]


if __name__ == "__main__":
    import argparse
    import json

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in", dest="in_path", default="data/processed/nyc_311_clean.csv")
    args = p.parse_args()
    df = pd.read_csv(args.in_path, low_memory=False, parse_dates=["created_date", "closed_date"])
    issues = run_all(df)
    print(json.dumps(issues, indent=2))
