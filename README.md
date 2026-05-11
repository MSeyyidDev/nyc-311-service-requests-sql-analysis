# NYC 311 Service Requests — SQL & Data Quality Case Study

[![CI](https://github.com/MSeyyidDev/nyc-311-service-requests-sql-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/MSeyyidDev/nyc-311-service-requests-sql-analysis/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A reproducible SQL + data-quality case study on the **NYC 311 Service
Requests** dataset. The project treats 311 like the ticketing system of
a city-scale operations team and answers questions a real ops analyst
would ask: *what's getting reported, where, by whom, how fast does it
get closed, and what's wrong with the data?*

## Recruiter skim

| Item | Detail |
|---|---|
| Dataset | NYC Open Data 311 service requests |
| Scope | 50k-row API snapshot plus committed 1k-row sample for CI |
| Tools | SQL, Python, Pandas, SQLite, Matplotlib, pytest |
| Main signal | Operational analysis plus explicit data-quality rules |
| Best artifacts | [`sql/analysis_queries.sql`](sql/analysis_queries.sql), [`sql/quality_checks.sql`](sql/quality_checks.sql), [`reports/data_quality_report.md`](reports/data_quality_report.md), [`reports/figures/`](reports/figures/) |

## Why this dataset

NYC 311 is one of the largest publicly accessible ticketing systems in
the world — millions of tickets every year, dozens of agencies, every
borough, every channel (phone, mobile, online, walk-in). It is messy
in interesting ways: case-inconsistent boroughs, sparse legacy columns
(`taxi_company_borough`, `bridge_highway_segment`), occasional
`closed_date < created_date` rows, and a long tail of complaint types
that look suspiciously like typos. That makes it a great vehicle for
practising the *boring but essential* data-engineering work that a
production SQL analyst actually does every day.

## Data source & legal usage

- Dataset: [311 Service Requests from 2020 to Present](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9) (Socrata `erm2-nwe9`)
- API endpoint: `https://data.cityofnewyork.us/resource/erm2-nwe9.csv`
- License: [NYC Open Data Terms of Use](https://opendata.cityofnewyork.us/overview/#termsofuse) — public domain, freely redistributable.
- Attribution: **City of New York / NYC Open Data — 311 Service Requests**.

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.11+ |
| Data | Pandas 2.2, NumPy 2.1 |
| Storage | SQLite (stdlib `sqlite3` + SQLAlchemy 2.0) |
| Charts | Matplotlib 3.9 |
| Notebook | nbformat + nbclient + ipykernel |
| Tests | pytest 8 |
| Linting | ruff 0.8 |
| CI | GitHub Actions (Python 3.11 × 3.12 matrix) |

## Key questions answered

- Which complaint types and agencies dominate ticket volume?
- How is volume distributed across the five boroughs?
- What share of tickets is still open?
- How long do tickets actually take to close (median, by category)?
- When during the day are tickets opened?
- Which addresses are recurrence hotspots?
- How clean is the source data, and what are the most common defects?

## Project structure

```
nyc-311-service-requests-sql-analysis/
├── README.md
├── LICENSE
├── requirements.txt
├── pyproject.toml
├── data/
│   ├── raw/               # full 50k download (gitignored)
│   ├── processed/         # cleaned CSV (gitignored)
│   └── sample/            # 1k-row deterministic sample (committed)
├── reports/
│   ├── data_quality_report.md
│   ├── data_profile.{md,json}
│   └── figures/           # 6 PNGs
├── notebooks/
│   └── 01_exploratory_analysis.ipynb
├── src/
│   ├── download_data.py
│   ├── profile_data.py
│   ├── clean_data.py
│   ├── validate_data.py
│   ├── generate_figures.py
│   ├── generate_report.py
│   └── db.py
├── sql/
│   ├── create_tables.sql
│   ├── quality_checks.sql       (12 named queries)
│   └── analysis_queries.sql     (12 named queries)
├── docs/
│   ├── data_dictionary.md
│   ├── cleaning_decisions.md
│   ├── assumptions_and_limitations.md
│   └── methodology.md
├── tests/
│   └── test_validation.py       (19 tests)
└── .github/workflows/ci.yml
```

## How to reproduce

```powershell
# 1. Clone and enter
git clone https://github.com/MSeyyidDev/nyc-311-service-requests-sql-analysis
cd nyc-311-service-requests-sql-analysis

# 2. Create venv and install
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. (Optional) Download a fresh 50k-row slice from the API
python src/download_data.py --limit 50000 --out data/raw/nyc_311_raw.csv

# 4. Profile, validate, generate figures and report
python -m src.profile_data        --in data/sample/nyc_311_sample.csv --out-dir reports
python -m src.generate_figures    --in data/sample/nyc_311_sample.csv --out-dir reports/figures
python -m src.generate_report     --in data/sample/nyc_311_sample.csv --out reports/data_quality_report.md

# 5. Run the test suite
pytest -v
```

CI runs steps 4 and 5 automatically against the committed sample, so
you do not need network access to verify the project.

## Data quality issues found (50k snapshot)

| Rule | Severity | Count | Description |
|---|---|---:|---|
| `closed_before_created` | high | 2 | `closed_date` precedes `created_date` |
| `resolution_outliers` | medium | 2 | `resolution_hours` < 0 or > 365 days |
| `null_borough` | medium | 73 | borough is `Unspecified` / blank |
| `due_date_null` | info | ~50,000 | `due_date` is null in nearly every row |
| `descriptor_2_null` | info | ~31,800 | secondary descriptor sparsely used (~64% null) |
| `vehicle_type_null` | info | ~47,300 | legacy column, ~94% null |
| `taxi_company_borough_null` | info | ~49,800 | legacy column, ~99% null |
| `geo_outliers` | medium | 0 | none outside NYC bounding box |
| `duplicate_unique_keys` | high | 0 | primary key holds |
| `invalid_status` | medium | 0 | all statuses in canonical set |

Full detail is in [`reports/data_quality_report.md`](reports/data_quality_report.md).

## Example SQL queries

```sql
-- Top 10 complaint types
SELECT complaint_type, COUNT(*) AS n
FROM service_requests
GROUP BY complaint_type
ORDER BY n DESC
LIMIT 10;
```

```sql
-- Closed-before-created anomaly check
SELECT COUNT(*) AS rows_closed_before_created
FROM service_requests
WHERE closed_date IS NOT NULL
  AND created_date IS NOT NULL
  AND closed_date < created_date;
```

```sql
-- Mean resolution time by complaint type (SQLite has no PERCENTILE_CONT)
SELECT complaint_type,
       COUNT(*) AS resolved_count,
       ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours
FROM service_requests
WHERE resolution_hours BETWEEN 0 AND 8760
GROUP BY complaint_type
HAVING COUNT(*) >= 5
ORDER BY avg_resolution_hours DESC
LIMIT 15;
```

## Key findings (50k sample, 4-day window)

- **Illegal Parking dominates**: 8,775 tickets — about **17.5%** of all volume — by far the largest single category.
- **Brooklyn carries the most volume**: 16,454 tickets (**32.9%**), followed by Queens (23.5%), Manhattan (21.5%), Bronx (18.0%), and Staten Island (4.0%).
- **Two-thirds of tickets close fast**: 66% of tickets in the snapshot already have status `Closed`; the rest are split across `Open` (19.6%) and `In Progress` (13.2%).
- **Median resolution time is ~1.9 hours**, but the *mean* is ~8 hours — the distribution is heavily right-skewed.
- **Slowest categories**: `Sanitation Worker or Vehicle Complaint` (~54h avg), `Bus Stop Shelter Complaint` (~53h), `Rodent` (~47h, n=67).
- **Two real time-inversion bugs** were detected upstream (closed before created); both were preserved in the data so the validator surfaces them.
- **73 rows** have `borough = Unspecified` — these need geocoding from `latitude`/`longitude`, not deletion.
- **Long tail of legacy columns** (`taxi_*`, `bridge_highway_*`, `vehicle_type`, `due_date`) are >94% null and are good candidates for archival in a derived warehouse table.

## Charts

![Top complaint types](reports/figures/top_complaint_types.png)

![Requests by borough](reports/figures/requests_by_borough.png)

![Requests over time](reports/figures/requests_over_time.png)

![Requests by hour of day](reports/figures/requests_by_hour_of_day.png)

## Limitations

- The Socrata API is queried with `$limit=50000` and `$order=created_date DESC`, so the snapshot is biased toward very recent requests, not a calendar cross-section.
- Socrata does not guarantee stable ordering for ties; two consecutive downloads may differ slightly.
- The committed sample is 1,000 rows (`random_state=42`) drawn from the 50k slice — small enough to commit, large enough to demo.
- SQLite has no `PERCENTILE_CONT`, so the SQL median proxy uses `AVG`. The notebook computes the real median in pandas.
- The NYC bounding box (`lat 40.40–40.95`, `lon -74.27 – -73.68`) is a coarse envelope; for precise within-NYC filtering use the official borough shapefile.

## What I learned

- **Cleaning is 80% of the value.** The single line `borough.str.title()` collapses six borough labels (`BROOKLYN`, `Brooklyn`, `brooklyn`, `  Brooklyn `, etc.) into one — that one transformation makes every downstream group-by trustworthy.
- **Pure functions beat scripts.** Making `clean()` a pure function meant I could unit-test it with a tiny fixture and re-run the pipeline deterministically.
- **Hand-rolled validators are honest.** Pandera or Great Expectations are great for production, but writing seven simple rules by hand made the severity choices and edge cases explicit and auditable.
- **SQLite is enough for a case study.** The DDL + queries port to Postgres or DuckDB with minor edits; not having Docker in the loop made CI trivial.

## Next steps

- Move from a 50k Socrata slice to an incremental **dlt → DuckDB** pipeline that pulls newly created tickets daily.
- Add a **Pandera** schema in addition to the hand-rolled validators, for stricter enforcement at ingestion time.
- Geocode the `borough = Unspecified` rows from `latitude`/`longitude` against the official NYC borough shapefile.
- Add **agency-level SLAs** (target resolution time per complaint type) and report breaches.
- Replace SQLite with Postgres + dbt for a portable, multi-environment stack.

---

*Built by [Seyyid Sahin](https://github.com/MSeyyidDev). Feedback and pull requests welcome.*
