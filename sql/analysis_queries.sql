-- ===================================================================
-- Analytical queries for service_requests.
-- Each block has a `-- name:` header and a one-line purpose.
-- All queries are SQLite-compatible; some metrics use AVG instead of
-- median because SQLite lacks PERCENTILE_CONT.
-- ===================================================================

-- name: top_complaint_types
-- Purpose: Most frequent complaint categories overall (top 20).
SELECT complaint_type, COUNT(*) AS request_count
FROM service_requests
WHERE complaint_type IS NOT NULL AND complaint_type <> ''
GROUP BY complaint_type
ORDER BY request_count DESC
LIMIT 20;

-- name: requests_by_borough
-- Purpose: Volume share by borough.
SELECT
    COALESCE(NULLIF(borough,''), 'Unknown') AS borough,
    COUNT(*) AS request_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM service_requests), 2) AS pct
FROM service_requests
GROUP BY borough
ORDER BY request_count DESC;

-- name: requests_by_agency
-- Purpose: Which agencies receive the most tickets.
SELECT agency, agency_name, COUNT(*) AS request_count
FROM service_requests
WHERE agency IS NOT NULL AND agency <> ''
GROUP BY agency, agency_name
ORDER BY request_count DESC
LIMIT 15;

-- name: requests_by_status
-- Purpose: Distribution of ticket status values.
SELECT
    COALESCE(NULLIF(status,''),'(blank)') AS status,
    COUNT(*) AS n,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM service_requests), 2) AS pct
FROM service_requests
GROUP BY status
ORDER BY n DESC;

-- name: requests_per_day_or_month
-- Purpose: Daily volume time series.
SELECT
    substr(created_date, 1, 10) AS day,
    COUNT(*) AS request_count
FROM service_requests
WHERE created_date IS NOT NULL AND created_date <> ''
GROUP BY day
ORDER BY day;

-- name: median_resolution_hours_by_complaint
-- Purpose: Average (proxy for median) resolution time by complaint type.
-- Note: SQLite lacks PERCENTILE_CONT; use AVG as a documented fallback.
SELECT complaint_type,
       COUNT(*) AS resolved_count,
       ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours
FROM service_requests
WHERE resolution_hours IS NOT NULL
  AND resolution_hours BETWEEN 0 AND 8760
  AND complaint_type IS NOT NULL AND complaint_type <> ''
GROUP BY complaint_type
HAVING COUNT(*) >= 5
ORDER BY avg_resolution_hours DESC
LIMIT 25;

-- name: pct_open_vs_closed_by_borough
-- Purpose: Resolution rate by borough.
SELECT
    COALESCE(NULLIF(borough,''),'Unknown') AS borough,
    SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END) AS closed_count,
    SUM(CASE WHEN is_resolved = 0 THEN 1 ELSE 0 END) AS open_count,
    ROUND(100.0 * SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_closed
FROM service_requests
GROUP BY borough
ORDER BY pct_closed DESC;

-- name: top_complaints_by_borough
-- Purpose: Per-borough top complaint type (cross-tab style).
WITH ranked AS (
    SELECT
        COALESCE(NULLIF(borough,''),'Unknown') AS borough,
        complaint_type,
        COUNT(*) AS n
    FROM service_requests
    WHERE complaint_type IS NOT NULL AND complaint_type <> ''
    GROUP BY borough, complaint_type
)
SELECT borough, complaint_type, n
FROM ranked r
WHERE n = (SELECT MAX(r2.n) FROM ranked r2 WHERE r2.borough = r.borough)
ORDER BY n DESC;

-- name: peak_hour_of_request_creation
-- Purpose: Hour-of-day distribution of ticket creation.
SELECT
    CAST(substr(created_date, 12, 2) AS INTEGER) AS hour_of_day,
    COUNT(*) AS request_count
FROM service_requests
WHERE created_date IS NOT NULL AND created_date <> ''
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- name: slowest_resolved_complaint_categories
-- Purpose: Top complaint types by average resolution time (slowest first).
SELECT complaint_type,
       COUNT(*) AS resolved_count,
       ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours
FROM service_requests
WHERE resolution_hours IS NOT NULL AND resolution_hours BETWEEN 0 AND 8760
GROUP BY complaint_type
HAVING COUNT(*) >= 5
ORDER BY avg_resolution_hours DESC
LIMIT 15;

-- name: requests_by_channel
-- Purpose: How tickets enter the system (phone, web, mobile, etc.).
SELECT
    COALESCE(NULLIF(open_data_channel_type,''),'(unknown)') AS channel,
    COUNT(*) AS request_count
FROM service_requests
GROUP BY channel
ORDER BY request_count DESC;

-- name: recurrence_hotspots
-- Purpose: Top 20 incident addresses by request count.
SELECT incident_address, COUNT(*) AS request_count
FROM service_requests
WHERE incident_address IS NOT NULL AND incident_address <> ''
GROUP BY incident_address
ORDER BY request_count DESC
LIMIT 20;
