-- ===================================================================
-- Data quality checks for service_requests.
-- Each query is preceded by a `-- name:` header and a short purpose.
-- Designed for SQLite (no window-function specifics required).
-- ===================================================================

-- name: qc_total_rows
-- Purpose: Sanity baseline — how many rows are in the loaded sample.
SELECT COUNT(*) AS total_rows
FROM service_requests;

-- name: qc_null_counts_per_column
-- Purpose: Per-column null counts, returned as one wide row.
-- Note: SQLite has no information_schema, so columns are explicit.
SELECT
    SUM(CASE WHEN unique_key            IS NULL OR unique_key            = '' THEN 1 ELSE 0 END) AS unique_key_null,
    SUM(CASE WHEN created_date          IS NULL OR created_date          = '' THEN 1 ELSE 0 END) AS created_date_null,
    SUM(CASE WHEN closed_date           IS NULL OR closed_date           = '' THEN 1 ELSE 0 END) AS closed_date_null,
    SUM(CASE WHEN agency                IS NULL OR agency                = '' THEN 1 ELSE 0 END) AS agency_null,
    SUM(CASE WHEN complaint_type        IS NULL OR complaint_type        = '' THEN 1 ELSE 0 END) AS complaint_type_null,
    SUM(CASE WHEN descriptor            IS NULL OR descriptor            = '' THEN 1 ELSE 0 END) AS descriptor_null,
    SUM(CASE WHEN borough               IS NULL OR borough               = '' THEN 1 ELSE 0 END) AS borough_null,
    SUM(CASE WHEN status                IS NULL OR status                = '' THEN 1 ELSE 0 END) AS status_null,
    SUM(CASE WHEN incident_zip          IS NULL OR incident_zip          = '' THEN 1 ELSE 0 END) AS incident_zip_null,
    SUM(CASE WHEN latitude              IS NULL                                THEN 1 ELSE 0 END) AS latitude_null,
    SUM(CASE WHEN longitude             IS NULL                                THEN 1 ELSE 0 END) AS longitude_null
FROM service_requests;

-- name: qc_duplicate_unique_keys
-- Purpose: unique_key should be the primary key — surface any duplicates.
SELECT unique_key, COUNT(*) AS occurrences
FROM service_requests
WHERE unique_key IS NOT NULL AND unique_key <> ''
GROUP BY unique_key
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;

-- name: qc_invalid_status_values
-- Purpose: Statuses outside the documented set may indicate ingestion drift.
SELECT status, COUNT(*) AS n
FROM service_requests
WHERE status NOT IN ('Open','Closed','Pending','In Progress','Assigned','Started','Resolved','Draft')
   OR status IS NULL
GROUP BY status
ORDER BY n DESC;

-- name: qc_closed_before_created
-- Purpose: closed_date should never precede created_date.
SELECT COUNT(*) AS rows_closed_before_created
FROM service_requests
WHERE closed_date IS NOT NULL
  AND created_date IS NOT NULL
  AND closed_date < created_date;

-- name: qc_open_with_closed_date_set
-- Purpose: An "Open" status with a populated closed_date is contradictory.
SELECT COUNT(*) AS rows_open_with_closed_date
FROM service_requests
WHERE status = 'Open'
  AND closed_date IS NOT NULL
  AND closed_date <> '';

-- name: qc_resolution_time_outliers
-- Purpose: resolution_hours <0 or > 365 days hints at bad timestamps.
SELECT COUNT(*) AS outlier_count
FROM service_requests
WHERE resolution_hours IS NOT NULL
  AND (resolution_hours < 0 OR resolution_hours > 8760);

-- name: qc_unknown_borough_values
-- Purpose: Surface borough values that are not one of the five real boroughs.
SELECT borough, COUNT(*) AS n
FROM service_requests
WHERE borough IS NULL
   OR borough = ''
   OR borough NOT IN ('Bronx','Brooklyn','Manhattan','Queens','Staten Island')
GROUP BY borough
ORDER BY n DESC;

-- name: qc_future_dated_requests
-- Purpose: created_date should never be in the future.
SELECT COUNT(*) AS future_rows
FROM service_requests
WHERE created_date IS NOT NULL
  AND created_date > strftime('%Y-%m-%d %H:%M:%S','now');

-- name: qc_complaint_type_typos
-- Purpose: Identify low-frequency complaint types that may be typos / drift.
SELECT complaint_type, COUNT(*) AS n
FROM service_requests
WHERE complaint_type IS NOT NULL AND complaint_type <> ''
GROUP BY complaint_type
HAVING COUNT(*) <= 2
ORDER BY n ASC, complaint_type ASC;

-- name: qc_agency_acronym_consistency
-- Purpose: Each (agency, agency_name) pair should be 1:1; mismatches indicate drift.
SELECT agency, COUNT(DISTINCT agency_name) AS distinct_names
FROM service_requests
WHERE agency IS NOT NULL AND agency <> ''
GROUP BY agency
HAVING COUNT(DISTINCT agency_name) > 1
ORDER BY distinct_names DESC;

-- name: qc_geo_outliers
-- Purpose: Coordinates outside the NYC bounding box are suspicious.
SELECT COUNT(*) AS outside_nyc
FROM service_requests
WHERE latitude IS NOT NULL
  AND longitude IS NOT NULL
  AND (latitude < 40.40 OR latitude > 40.95
       OR longitude < -74.27 OR longitude > -73.68);
