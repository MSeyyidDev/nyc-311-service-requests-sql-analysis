"""Profile a CSV dataset: per-column null %, dtype, distinct count, top values.

Writes:
    reports/data_profile.json
    reports/data_profile.md
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def profile_dataframe(df: pd.DataFrame, top_n: int = 5) -> dict[str, Any]:
    n_rows = len(df)
    columns: dict[str, Any] = {}
    for col in df.columns:
        series = df[col]
        non_null = series.notna().sum()
        null_pct = 0.0 if n_rows == 0 else (1 - non_null / n_rows) * 100
        try:
            distinct = int(series.nunique(dropna=True))
        except TypeError:
            distinct = -1
        try:
            top = series.value_counts(dropna=True).head(top_n).to_dict()
            top = {str(k): int(v) for k, v in top.items()}
        except TypeError:
            top = {}
        columns[col] = {
            "dtype": str(series.dtype),
            "null_pct": round(float(null_pct), 2),
            "non_null_count": int(non_null),
            "distinct_count": distinct,
            "top_values": top,
        }
    return {"row_count": int(n_rows), "column_count": int(df.shape[1]), "columns": columns}


def profile_to_markdown(profile: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Data Profile\n")
    lines.append(f"- **Rows**: {profile['row_count']:,}")
    lines.append(f"- **Columns**: {profile['column_count']:,}\n")
    lines.append("## Per-column summary\n")
    lines.append("| Column | Dtype | Null % | Distinct | Top values |")
    lines.append("|---|---|---:|---:|---|")
    for name, meta in profile["columns"].items():
        top_str = ", ".join(f"{k} ({v})" for k, v in list(meta["top_values"].items())[:3])
        lines.append(
            f"| `{name}` | {meta['dtype']} | {meta['null_pct']:.1f} | "
            f"{meta['distinct_count']:,} | {top_str} |"
        )
    return "\n".join(lines) + "\n"


def main(in_path: Path, out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(in_path, low_memory=False)
    profile = profile_dataframe(df)
    json_path = out_dir / "data_profile.json"
    md_path = out_dir / "data_profile.md"
    json_path.write_text(json.dumps(profile, indent=2), encoding="utf-8")
    md_path.write_text(profile_to_markdown(profile), encoding="utf-8")
    return json_path, md_path


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in", dest="in_path", default="data/sample/nyc_311_sample.csv")
    p.add_argument("--out-dir", dest="out_dir", default="reports")
    args = p.parse_args()
    j, m = main(Path(args.in_path), Path(args.out_dir))
    print(f"Wrote {j} and {m}")
