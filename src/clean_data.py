"""Type-safe cleaning for NYC 311 Service Requests.

Transformations:
    * Trim whitespace from object columns.
    * Parse ``created_date``, ``closed_date``, ``due_date``, ``resolution_action_updated_date``
      to pandas datetime (NaT on parse failure).
    * Normalize ``borough`` casing to Title Case ("Brooklyn" not "BROOKLYN") and
      replace blank/"Unspecified"/"UNKNOWN" with NaN.
    * Drop rows that are entirely NaN.
    * Derive:
        - ``resolution_hours``: (closed_date - created_date) in hours, NaN if either missing.
        - ``is_resolved``: True if status in {Closed, Resolved} else False.

Designed to be deterministic and side-effect free for tests.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATETIME_COLUMNS: tuple[str, ...] = (
    "created_date",
    "closed_date",
    "due_date",
    "resolution_action_updated_date",
)

RESOLVED_STATUSES: frozenset[str] = frozenset({"Closed", "Resolved"})

VALID_BOROUGHS: frozenset[str] = frozenset(
    {"Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"}
)


def _strip_object_columns(df: pd.DataFrame) -> pd.DataFrame:
    obj_cols = df.select_dtypes(include="object").columns
    for col in obj_cols:
        df[col] = df[col].astype("string").str.strip()
    return df


def _parse_datetimes(df: pd.DataFrame) -> pd.DataFrame:
    for col in DATETIME_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", utc=False)
    return df


def _normalize_borough(df: pd.DataFrame) -> pd.DataFrame:
    if "borough" not in df.columns:
        return df
    s = df["borough"].astype("string").str.strip().str.title()
    s = s.replace({"": pd.NA, "Unspecified": pd.NA, "Unknown": pd.NA, "N/A": pd.NA})
    df["borough"] = s
    return df


def _derive_resolution(df: pd.DataFrame) -> pd.DataFrame:
    if "created_date" in df.columns and "closed_date" in df.columns:
        delta = df["closed_date"] - df["created_date"]
        df["resolution_hours"] = delta.dt.total_seconds() / 3600.0
    else:
        df["resolution_hours"] = np.nan

    if "status" in df.columns:
        df["is_resolved"] = df["status"].isin(RESOLVED_STATUSES).astype(bool)
    else:
        df["is_resolved"] = False
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Apply the full cleaning pipeline. Returns a new DataFrame."""
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame()

    out = df.copy()
    out = _strip_object_columns(out)
    out = _parse_datetimes(out)
    out = _normalize_borough(out)
    out = out.dropna(how="all")
    out = _derive_resolution(out)
    return out.reset_index(drop=True)


def clean_file(in_path: Path, out_path: Path) -> Path:
    in_path = Path(in_path)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(in_path, low_memory=False)
    cleaned = clean(df)
    cleaned.to_csv(out_path, index=False)
    return out_path


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in", dest="in_path", default="data/raw/nyc_311_raw.csv")
    p.add_argument("--out", dest="out_path", default="data/processed/nyc_311_clean.csv")
    args = p.parse_args()
    written = clean_file(Path(args.in_path), Path(args.out_path))
    print(f"Wrote cleaned data to {written}")
