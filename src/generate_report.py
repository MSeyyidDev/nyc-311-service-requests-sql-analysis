"""Build reports/data_quality_report.md from the actual cleaned sample.

All numbers in the report are computed at run-time from the data — no
placeholders, no hard-coded values.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .clean_data import clean
from .validate_data import run_all


def _fmt_int(n: float | int) -> str:
    return f"{int(n):,}"


def _fmt_pct(p: float) -> str:
    return f"{p:.1f}%"


def build_report(df_raw: pd.DataFrame) -> str:
    df = clean(df_raw)
    n = len(df)
    cols = df.shape[1]

    # Null analysis
    null_pct = (df.isna().mean() * 100).sort_values(ascending=False)

    # Duplicates
    dup_count = int(df["unique_key"].duplicated(keep=False).sum()) if "unique_key" in df else 0

    # Time validity
    closed_before_created = 0
    if "created_date" in df and "closed_date" in df:
        mask = df["closed_date"].notna() & df["created_date"].notna() & (
            df["closed_date"] < df["created_date"]
        )
        closed_before_created = int(mask.sum())

    future_dated = 0
    if "created_date" in df:
        future_dated = int((df["created_date"] > pd.Timestamp.now()).sum())

    # Geographic
    geo_outliers = 0
    if "latitude" in df and "longitude" in df:
        lat = pd.to_numeric(df["latitude"], errors="coerce")
        lon = pd.to_numeric(df["longitude"], errors="coerce")
        valid = lat.notna() & lon.notna()
        geo_outliers = int((
            valid & ((lat < 40.40) | (lat > 40.95) | (lon < -74.27) | (lon > -73.68))
        ).sum())

    # Categorical
    invalid_borough = 0
    if "borough" in df:
        valid_set = {"Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"}
        invalid_borough = int((df["borough"].notna() & ~df["borough"].isin(valid_set)).sum())

    # Resolution
    res = df["resolution_hours"].dropna()
    res_filtered = res[res.between(0, 24 * 365)]
    res_outliers = int((res < 0).sum() + (res > 24 * 365).sum())

    # Top categories
    top_boroughs = df["borough"].fillna("Unknown").value_counts()
    top_status = df["status"].value_counts()

    # Date range
    dmin = df["created_date"].min()
    dmax = df["created_date"].max()

    issues = run_all(df)
    issues_sorted = sorted(issues, key=lambda d: -d["count"])

    lines: list[str] = []
    lines.append("# NYC 311 Service Requests — Data Quality Report\n")
    lines.append(
        "*Generated automatically by `src/generate_report.py` from the committed "
        "sample data. All figures are real, not placeholders.*\n"
    )

    lines.append("## Overview\n")
    lines.append(
        "This report profiles a sample of the NYC 311 Service Requests dataset, "
        "highlighting null patterns, duplicate keys, time-field anomalies, "
        "geographic outliers, and resolution-time distributions. The objective "
        "is to surface concrete data quality issues so downstream analyses can "
        "filter, repair, or annotate them."
    )

    lines.append("\n## Dataset Snapshot\n")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Rows | {_fmt_int(n)} |")
    lines.append(f"| Columns | {_fmt_int(cols)} |")
    lines.append(f"| Date range (created_date) | {dmin} - {dmax} |")
    lines.append(f"| Distinct complaint types | {_fmt_int(df['complaint_type'].nunique())} |")
    lines.append(f"| Distinct agencies | {_fmt_int(df['agency'].nunique())} |")
    lines.append(f"| Boroughs present | {_fmt_int(df['borough'].nunique(dropna=True))} |")

    lines.append("\n## Schema & Types\n")
    lines.append("| Column | Dtype |")
    lines.append("|---|---|")
    for col in df.columns:
        lines.append(f"| `{col}` | {df[col].dtype} |")

    lines.append("\n## Null Analysis\n")
    lines.append("Top 10 columns by null share:\n")
    lines.append("| Column | Null % |")
    lines.append("|---|---:|")
    for col, pct in null_pct.head(10).items():
        lines.append(f"| `{col}` | {pct:.1f}% |")

    lines.append("\n## Duplicate Analysis\n")
    lines.append(f"- Duplicate `unique_key` rows: **{_fmt_int(dup_count)}**")
    lines.append(
        f"- Distinct `unique_key` values: **{_fmt_int(df['unique_key'].nunique())}** "
        f"(of {_fmt_int(n)} rows)"
    )

    lines.append("\n## Time-field Validity\n")
    lines.append(f"- Rows where `closed_date` < `created_date`: **{closed_before_created}**")
    lines.append(f"- Rows with `created_date` in the future: **{future_dated}**")
    lines.append(
        f"- Resolution-time outliers (negative or > 365 days): **{res_outliers}**"
    )
    if not res_filtered.empty:
        lines.append(
            f"- Resolution hours — min/median/mean/max (clipped): "
            f"**{res_filtered.min():.2f} / {res_filtered.median():.2f} / "
            f"{res_filtered.mean():.2f} / {res_filtered.max():.2f}**"
        )

    lines.append("\n## Geographic Validity\n")
    lines.append(f"- Rows outside NYC bounding box: **{geo_outliers}**")
    lines.append(
        "- Bounding box used: lat 40.40 to 40.95, lon -74.27 to -73.68 "
        "(rough envelope of the five boroughs)."
    )

    lines.append("\n## Categorical Consistency\n")
    lines.append(f"- Borough values not in canonical set: **{invalid_borough}**")
    lines.append("- Borough distribution:")
    for k, v in top_boroughs.items():
        lines.append(f"  - {k}: {_fmt_int(v)} ({_fmt_pct(100 * v / n)})")
    lines.append("- Status distribution:")
    for k, v in top_status.items():
        lines.append(f"  - {k}: {_fmt_int(v)} ({_fmt_pct(100 * v / n)})")

    lines.append("\n## Resolution-time Analysis\n")
    lines.append(
        f"- Closed/Resolved rows in sample: **{int(df['is_resolved'].sum())}** "
        f"({_fmt_pct(100 * df['is_resolved'].mean())})"
    )
    if not res_filtered.empty:
        slow = (
            df[df["resolution_hours"].between(0, 24 * 365)]
            .groupby("complaint_type")["resolution_hours"]
            .agg(["mean", "count"])
            .query("count >= 5")
            .sort_values("mean", ascending=False)
            .head(5)
        )
        if not slow.empty:
            lines.append("- Top 5 slowest complaint types (avg hours, n>=5):")
            for ctype, row in slow.iterrows():
                lines.append(
                    f"  - {ctype}: {row['mean']:.1f}h (n={int(row['count'])})"
                )

    lines.append("\n## Top 10 Issues Found\n")
    lines.append("| Rule | Severity | Count | Description |")
    lines.append("|---|---|---:|---|")
    for issue in issues_sorted[:10]:
        lines.append(
            f"| `{issue['rule']}` | {issue['severity']} | {_fmt_int(issue['count'])} | "
            f"{issue['description']} |"
        )

    lines.append("\n## Recommendations\n")
    lines.append("1. Treat `borough` as nullable and add an explicit `Unknown` / `Unspecified` bucket in dashboards rather than dropping those rows.")
    lines.append("2. Add an upstream check that `closed_date >= created_date` and reject violators.")
    lines.append("3. For latency metrics, clip `resolution_hours` to `[0, 8760]` (one year) before averaging — outliers above that are usually data entry errors, not real long-running tickets.")
    lines.append("4. Coordinates flagged outside the NYC bounding box should be re-geocoded from `incident_address` or dropped from spatial joins.")
    lines.append("5. Surface duplicate `unique_key` values to the data steward; the column is documented as the primary key.")
    lines.append("6. Track the rate of `(blank)` / `Unspecified` borough values over time as an ingestion-health KPI.")

    return "\n".join(lines) + "\n"


def main(in_path: Path, out_path: Path) -> Path:
    df_raw = pd.read_csv(in_path, low_memory=False)
    text = build_report(df_raw)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in", dest="in_path", default="data/sample/nyc_311_sample.csv")
    p.add_argument("--out", dest="out_path", default="reports/data_quality_report.md")
    args = p.parse_args()
    written = main(Path(args.in_path), Path(args.out_path))
    print(f"Wrote {written}")
