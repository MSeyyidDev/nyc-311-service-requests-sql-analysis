# NYC 311 Service Requests — Data Quality Report

*Generated automatically by `src/generate_report.py` from the committed sample data. All figures are real, not placeholders.*

## Overview

This report profiles a sample of the NYC 311 Service Requests dataset, highlighting null patterns, duplicate keys, time-field anomalies, geographic outliers, and resolution-time distributions. The objective is to surface concrete data quality issues so downstream analyses can filter, repair, or annotate them.

## Dataset Snapshot

| Metric | Value |
|---|---|
| Rows | 50,000 |
| Columns | 46 |
| Date range (created_date) | 2026-05-04 12:03:31 - 2026-05-09 02:32:59 |
| Distinct complaint types | 150 |
| Distinct agencies | 14 |
| Boroughs present | 5 |

## Schema & Types

| Column | Dtype |
|---|---|
| `unique_key` | int64 |
| `created_date` | datetime64[ns] |
| `closed_date` | datetime64[ns] |
| `agency` | string |
| `agency_name` | string |
| `complaint_type` | string |
| `descriptor` | string |
| `descriptor_2` | string |
| `location_type` | string |
| `incident_zip` | float64 |
| `incident_address` | string |
| `street_name` | string |
| `cross_street_1` | string |
| `cross_street_2` | string |
| `intersection_street_1` | string |
| `intersection_street_2` | string |
| `address_type` | string |
| `city` | string |
| `landmark` | string |
| `facility_type` | string |
| `status` | string |
| `due_date` | datetime64[ns] |
| `resolution_description` | string |
| `resolution_action_updated_date` | datetime64[ns] |
| `community_board` | string |
| `council_district` | float64 |
| `police_precinct` | string |
| `bbl` | float64 |
| `borough` | string |
| `x_coordinate_state_plane` | float64 |
| `y_coordinate_state_plane` | float64 |
| `open_data_channel_type` | string |
| `park_facility_name` | string |
| `park_borough` | string |
| `vehicle_type` | string |
| `taxi_company_borough` | string |
| `taxi_pick_up_location` | string |
| `bridge_highway_name` | string |
| `bridge_highway_direction` | string |
| `road_ramp` | string |
| `bridge_highway_segment` | string |
| `latitude` | float64 |
| `longitude` | float64 |
| `location` | string |
| `resolution_hours` | float64 |
| `is_resolved` | bool |

## Null Analysis

Top 10 columns by null share:

| Column | Null % |
|---|---:|
| `taxi_company_borough` | 99.9% |
| `road_ramp` | 99.7% |
| `facility_type` | 99.7% |
| `due_date` | 99.7% |
| `bridge_highway_direction` | 99.7% |
| `bridge_highway_name` | 99.4% |
| `bridge_highway_segment` | 99.4% |
| `taxi_pick_up_location` | 98.8% |
| `vehicle_type` | 94.5% |
| `descriptor_2` | 63.7% |

## Duplicate Analysis

- Duplicate `unique_key` rows: **0**
- Distinct `unique_key` values: **50,000** (of 50,000 rows)

## Time-field Validity

- Rows where `closed_date` < `created_date`: **2**
- Rows with `created_date` in the future: **0**
- Resolution-time outliers (negative or > 365 days): **2**
- Resolution hours — min/median/mean/max (clipped): **0.00 / 1.91 / 8.03 / 103.00**

## Geographic Validity

- Rows outside NYC bounding box: **0**
- Bounding box used: lat 40.40 to 40.95, lon -74.27 to -73.68 (rough envelope of the five boroughs).

## Categorical Consistency

- Borough values not in canonical set: **0**
- Borough distribution:
  - Brooklyn: 16,454 (32.9%)
  - Queens: 11,745 (23.5%)
  - Manhattan: 10,730 (21.5%)
  - Bronx: 8,987 (18.0%)
  - Staten Island: 2,011 (4.0%)
  - Unknown: 73 (0.1%)
- Status distribution:
  - Closed: 33,025 (66.0%)
  - Open: 9,813 (19.6%)
  - In Progress: 6,625 (13.2%)
  - Started: 192 (0.4%)
  - Assigned: 183 (0.4%)
  - Pending: 162 (0.3%)

## Resolution-time Analysis

- Closed/Resolved rows in sample: **33025** (66.0%)
- Top 5 slowest complaint types (avg hours, n>=5):
  - Sanitation Worker or Vehicle Complaint: 53.9h (n=20)
  - Unsanitary Animal Pvt Property: 52.9h (n=8)
  - Bus Stop Shelter Complaint: 52.8h (n=6)
  - Unsanitary Pigeon Condition: 51.2h (n=6)
  - Rodent: 46.8h (n=67)

## Top 10 Issues Found

| Rule | Severity | Count | Description |
|---|---|---:|---|
| `closed_before_created` | high | 2 | Rows where closed_date precedes created_date. |
| `resolution_outliers` | medium | 2 | Rows with negative resolution_hours or >365 days. |
| `invalid_borough` | medium | 0 | Rows with borough not in ['Bronx', 'Brooklyn', 'Manhattan', 'Queens', 'Staten Island']. |
| `future_dated` | high | 0 | Rows where created_date is in the future. |
| `invalid_status` | medium | 0 | Rows with status not in ['Assigned', 'Closed', 'Draft', 'In Progress', 'Open', 'Pending', 'Resolved', 'Started']. |
| `duplicate_unique_keys` | high | 0 | Rows where unique_key is not unique. |
| `geo_outliers` | medium | 0 | Rows with lat/lon outside NYC bounding box (40.4..40.95, -74.27..-73.68). |

## Recommendations

1. Treat `borough` as nullable and add an explicit `Unknown` / `Unspecified` bucket in dashboards rather than dropping those rows.
2. Add an upstream check that `closed_date >= created_date` and reject violators.
3. For latency metrics, clip `resolution_hours` to `[0, 8760]` (one year) before averaging — outliers above that are usually data entry errors, not real long-running tickets.
4. Coordinates flagged outside the NYC bounding box should be re-geocoded from `incident_address` or dropped from spatial joins.
5. Surface duplicate `unique_key` values to the data steward; the column is documented as the primary key.
6. Track the rate of `(blank)` / `Unspecified` borough values over time as an ingestion-health KPI.
