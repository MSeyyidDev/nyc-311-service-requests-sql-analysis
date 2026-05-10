"""Generate at least 6 PNG charts under reports/figures/.

Run:
    python src/generate_figures.py --in data/sample/nyc_311_sample.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt
import pandas as pd

from .clean_data import clean

DPI = 120
SOURCE = "Source: City of New York / NYC Open Data — 311 Service Requests"


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def fig_top_complaint_types(df: pd.DataFrame, out: Path) -> Path:
    top = df["complaint_type"].value_counts().head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    top.iloc[::-1].plot.barh(ax=ax, color="#2e86de")
    ax.set_title("Top 15 Complaint Types", fontsize=13, fontweight="bold")
    ax.set_xlabel("Number of requests")
    ax.set_ylabel("Complaint type")
    ax.figure.text(0.01, -0.01, SOURCE, fontsize=8, color="#555")
    p = out / "top_complaint_types.png"
    _save(fig, p)
    return p


def fig_requests_by_borough(df: pd.DataFrame, out: Path) -> Path:
    counts = df["borough"].fillna("Unknown").value_counts()
    fig, ax = plt.subplots(figsize=(8, 5))
    counts.plot.bar(ax=ax, color="#10ac84")
    ax.set_title("Requests by Borough", fontsize=13, fontweight="bold")
    ax.set_xlabel("Borough")
    ax.set_ylabel("Number of requests")
    ax.tick_params(axis="x", rotation=20)
    ax.figure.text(0.01, -0.02, SOURCE, fontsize=8, color="#555")
    p = out / "requests_by_borough.png"
    _save(fig, p)
    return p


def fig_median_resolution_by_complaint(df: pd.DataFrame, out: Path) -> Path:
    valid = df[df["resolution_hours"].between(0, 24 * 365)].copy()
    grp = (
        valid.groupby("complaint_type")["resolution_hours"]
        .agg(["median", "count"])
        .query("count >= 5")
        .sort_values("median", ascending=False)
        .head(15)
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    grp["median"].iloc[::-1].plot.barh(ax=ax, color="#ee5253")
    ax.set_title("Median Resolution Hours by Complaint Type (Top 15)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Median hours to resolution")
    ax.set_ylabel("Complaint type")
    ax.figure.text(0.01, -0.01, SOURCE, fontsize=8, color="#555")
    p = out / "median_resolution_hours_by_complaint.png"
    _save(fig, p)
    return p


def fig_open_vs_closed(df: pd.DataFrame, out: Path) -> Path:
    counts = df["status"].fillna("(blank)").value_counts()
    fig, ax = plt.subplots(figsize=(8, 5))
    counts.plot.bar(ax=ax, color="#576574")
    ax.set_title("Status Distribution", fontsize=13, fontweight="bold")
    ax.set_xlabel("Status")
    ax.set_ylabel("Number of requests")
    ax.tick_params(axis="x", rotation=15)
    ax.figure.text(0.01, -0.02, SOURCE, fontsize=8, color="#555")
    p = out / "open_vs_closed_status.png"
    _save(fig, p)
    return p


def fig_requests_over_time(df: pd.DataFrame, out: Path) -> Path:
    s = df["created_date"].dt.floor("D").value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(11, 5))
    s.plot(ax=ax, color="#0984e3", marker="o", linewidth=1.2, markersize=3)
    ax.set_title("Daily Service Request Volume", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Number of requests")
    ax.grid(True, alpha=0.3)
    ax.figure.text(0.01, -0.02, SOURCE, fontsize=8, color="#555")
    p = out / "requests_over_time.png"
    _save(fig, p)
    return p


def fig_requests_by_hour(df: pd.DataFrame, out: Path) -> Path:
    hours = df["created_date"].dt.hour
    counts = hours.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(9, 5))
    counts.plot.bar(ax=ax, color="#9b59b6")
    ax.set_title("Requests by Hour of Day", fontsize=13, fontweight="bold")
    ax.set_xlabel("Hour of day (0-23)")
    ax.set_ylabel("Number of requests")
    ax.figure.text(0.01, -0.02, SOURCE, fontsize=8, color="#555")
    p = out / "requests_by_hour_of_day.png"
    _save(fig, p)
    return p


def main(in_path: Path, out_dir: Path) -> list[Path]:
    df_raw = pd.read_csv(in_path, low_memory=False)
    df = clean(df_raw)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [
        fig_top_complaint_types(df, out_dir),
        fig_requests_by_borough(df, out_dir),
        fig_median_resolution_by_complaint(df, out_dir),
        fig_open_vs_closed(df, out_dir),
        fig_requests_over_time(df, out_dir),
        fig_requests_by_hour(df, out_dir),
    ]
    return paths


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in", dest="in_path", default="data/sample/nyc_311_sample.csv")
    p.add_argument("--out-dir", dest="out_dir", default="reports/figures")
    args = p.parse_args()
    written = main(Path(args.in_path), Path(args.out_dir))
    for w in written:
        print(f"Wrote {w}")
