# Assumptions & Limitations

This project is a **case study**, not a production pipeline. Be aware
of the following before drawing operational conclusions.

## Sampling

- The Socrata API call in `src/download_data.py` requests at most
  50,000 rows ordered by `created_date DESC`. That means the
  download is biased toward **recent** requests, not a calendar-year
  cross-section.
- The committed `data/sample/nyc_311_sample.csv` is a deterministic
  1,000-row random sample (`random_state=42`) of those 50,000 rows.
  It is intentionally small so it can be committed to Git and used
  by CI without network access.
- Any per-day or per-month volume number from the sample reflects
  only the few-day window the 50k slice covers.

## Socrata API ordering caveat

The Socrata API does not guarantee result ordering across pages
unless `$order` is specified. We pass `$order=created_date DESC`,
but ties are still resolved arbitrarily, so two consecutive calls
may not return identical row sets.

## SQLite vs Postgres

We chose **SQLite** because it requires zero infrastructure and works
offline / in CI. Trade-offs:

- SQLite has **no native datetime**; we store ISO-8601 strings and
  compare lexicographically (works because the format sorts correctly).
- SQLite has **no `PERCENTILE_CONT`**; the `median_resolution_hours_by_complaint`
  query falls back to `AVG`. The result is therefore *mean*, not median.
  This is documented inline in `sql/analysis_queries.sql`.
- For real production work, use Postgres, DuckDB, or BigQuery — the
  DDL and queries should port with minor changes.

## Data quality scope

The validation rules in `src/validate_data.py` cover the most common
failure modes (date inversions, future dates, geo outliers, status
drift, borough drift, duplicate keys). They are **not exhaustive** —
in particular, they do not check:

- Cross-field semantic consistency (e.g. *"is this complaint type
  actually plausible for this agency?"*).
- Entity-level deduplication (two rows that describe the same
  real-world incident from different sources).
- Address geocoding accuracy beyond a bounding box.

## NYC bounding box

The bounding box `lat 40.40–40.95`, `lon -74.27 – -73.68` is a
*rough* envelope of the five boroughs. A few legitimate edge cases
(e.g. far Rockaway) sit very close to the boundary; analysts who
need precise within-NYC filtering should use the official NYC borough
shapefile instead.
