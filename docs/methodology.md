# Methodology

## Goal

Treat NYC 311 as if it were the ticketing system of a city-scale
operations team. Answer:

1. *What gets reported, where, and through which channel?*
2. *How clean is the data feeding the analytics layer?*
3. *Where are the slowest categories — both real and artifacts of bad
   timestamps?*

## Pipeline

```
Socrata API
     |
     v
download_data.py  ──>  data/raw/nyc_311_raw.csv  (gitignored, 50k rows)
     |                            |
     |                            +──> sampled to data/sample/  (1k rows, committed)
     |
     v
clean_data.clean()  (pure function: dtypes, casing, derived cols)
     |
     v
        ┌────────────────────────────┬────────────────────────────┐
        v                            v                            v
profile_data         validate_data            db.load_sqlite ──> SQL queries
   (JSON+MD)         (rule list)                  (.db)              |
                                                                     v
                                                  generate_figures.py (PNGs)
                                                  generate_report.py (Markdown)
```

## Why SQLite

The whole point of the case study is to be **reproducible offline**.
SQLite ships with the Python standard library, the database lives in
a single file, and CI can recreate it from the committed sample in
under a second. For a real ops team, the same DDL and queries port
to Postgres or DuckDB with minimal edits.

## Reproducibility

- All Python deps are pinned in `requirements.txt`.
- `random_state=42` is hard-coded for sampling.
- The committed `data/sample/` lets CI run end-to-end without network
  access.
- All numbers in `reports/data_quality_report.md` are computed at
  run-time from the data — there are no hard-coded placeholders.

## Validation philosophy

We chose hand-rolled rules over Pandera / Great Expectations because:

1. We control exactly which severity to assign each finding.
2. Zero extra dependency surface.
3. The rule set is small enough (7 rules) that a hand-written
   implementation is easier to audit than configuration files.

## Statistical caveats

- We use `AVG` instead of true median for resolution time because
  SQLite has no `PERCENTILE_CONT`. The Pandas figures use the actual
  median.
- Resolution-time outliers (`< 0` or `> 8760` hours) are excluded
  from latency aggregates but counted separately in the DQ report.
