# Cleaning Decisions

Each transformation in `src/clean_data.py` is listed with the **why**.
The cleaning function is intentionally pure (input → output) so it can be
unit-tested and replayed.

## 1. Strip whitespace from all object columns

**Why:** The 311 export sometimes contains values like `"  Bronx "` or
`"NYPD "`. Trailing spaces silently break group-by and joins. We strip
once, up front, and never have to think about it again.

## 2. Parse date columns to `datetime64[ns]`

Columns: `created_date`, `closed_date`, `due_date`, `resolution_action_updated_date`.

**Why:** The CSV stores them as strings. We need real datetimes so we can
compute `resolution_hours = closed_date - created_date` and filter by
year/month. Parse failures become `NaT` (rather than raising), which we
treat as missing in downstream rules.

## 3. Normalize `borough` casing

The raw API returns `"BROOKLYN"`, `"MANHATTAN"`, etc. (upper-case) plus
`"Unspecified"` for unknowns.

**Why:** Title Case (`Brooklyn`) matches every other NYC dataset and
matches the canonical set used in our validation rules. We replace
`""`, `"Unspecified"`, `"Unknown"`, and `"N/A"` with `NaN` so they
behave like missing values rather than as their own category — except
in dashboards where we explicitly want to show an "Unknown" bucket.

## 4. Drop fully-empty rows

`df.dropna(how="all")`.

**Why:** A row that is null in every column carries no information.
This protects downstream group-bys from a phantom-row off-by-one.

## 5. Derive `resolution_hours`

`resolution_hours = (closed_date - created_date).total_seconds() / 3600`.

**Why:** Hours is the natural unit for service-desk analysis (most
tickets close in hours, not days). NaN when either timestamp is
missing. Negative values are flagged by the validator — they signal
real data entry errors (we found 2 in the 50k sample).

## 6. Derive `is_resolved`

`is_resolved = status in {"Closed", "Resolved"}`.

**Why:** A boolean is faster and clearer than re-checking the status
string everywhere. We chose `"Closed"` and `"Resolved"` as the
"finished" bucket; `"In Progress"`, `"Open"`, `"Pending"`, `"Assigned"`,
`"Started"`, and `"Draft"` are all treated as still open.

## 7. Reset the index

`df.reset_index(drop=True)`.

**Why:** After `dropna`, the index has gaps. Resetting keeps the
DataFrame deterministic so tests can assert on `df.loc[0, ...]`.

## What we deliberately do NOT do

- **We don't impute missing boroughs.** The right move is to re-geocode
  from `latitude`/`longitude`, not guess.
- **We don't drop the 2 closed-before-created rows.** They get flagged
  by the validator instead, so the issue stays visible.
- **We don't dedupe by `unique_key`.** The dataset is documented as
  uniquely keyed; if we ever see duplicates that's an upstream bug we
  want to surface, not hide.
- **We don't clip `resolution_hours` in the cleaning step.** Clipping
  is an analysis-time choice; we expose it via `BETWEEN 0 AND 8760` in
  the SQL queries instead.
