# Data Dictionary

Source: City of New York / NYC Open Data — *311 Service Requests from 2020 to Present*
(Socrata dataset id `erm2-nwe9`).
Public domain under [NYC Open Data Terms of Use](https://opendata.cityofnewyork.us/overview/#termsofuse).

The `Observed null %` column is computed from the 50,000-row sample fetched via
`src/download_data.py` and reflects the snapshot used to build this repository.

## Table: `service_requests`

| Column | Type | Description | Source notes | Observed null % |
|---|---|---|---|---:|
| `unique_key` | TEXT (PK) | System-generated request id. Primary key. | Provided as integer in the API; stored as TEXT for portability. | 0.0 |
| `created_date` | TEXT (ISO 8601) | When the request was opened. | Local NYC time, no timezone offset. | 0.0 |
| `closed_date` | TEXT (ISO 8601) | When the request was closed/resolved. | Null while the ticket is still open. | ~32% |
| `agency` | TEXT | Acronym of the responsible NYC agency. | e.g. `NYPD`, `HPD`, `DSNY`. | < 0.1 |
| `agency_name` | TEXT | Long name of the agency. | Should map 1:1 to `agency`. | < 0.1 |
| `complaint_type` | TEXT | High-level category. | ~94 distinct values in sample. | < 0.1 |
| `descriptor` | TEXT | Sub-category of the complaint. | Free-form-ish. | low |
| `descriptor_2` | TEXT | Secondary descriptor (newer field). | Sparse — only some complaint types use it. | ~64% |
| `location_type` | TEXT | e.g. `Residential Building`, `Sidewalk`. | | medium |
| `incident_zip` | TEXT | 5-digit ZIP. | Stored as text to preserve leading zeros. | low |
| `incident_address` | TEXT | Street address of the incident. | | medium |
| `street_name` | TEXT | Street where the incident occurred. | | medium |
| `cross_street_1` | TEXT | First cross street. | | high |
| `cross_street_2` | TEXT | Second cross street. | | high |
| `intersection_street_1` | TEXT | First intersection street. | | very high |
| `intersection_street_2` | TEXT | Second intersection street. | | very high |
| `address_type` | TEXT | `ADDRESS`, `INTERSECTION`, etc. | | low |
| `city` | TEXT | City name (often the borough name in upper-case). | | low |
| `landmark` | TEXT | Named landmark, if any. | | very high |
| `facility_type` | TEXT | DSNY/Park facility type. | Mostly null. | ~99% |
| `status` | TEXT | One of `Open`, `Closed`, `In Progress`, `Pending`, `Assigned`, `Started`. | Drives `is_resolved`. | 0.0 |
| `due_date` | TEXT | Service-level due date. | Often null in this slice. | ~100% |
| `resolution_description` | TEXT | What the agency did to close the ticket. | Free text. | ~32% |
| `resolution_action_updated_date` | TEXT | When `resolution_description` was last edited. | | ~28% |
| `community_board` | TEXT | NYC Community District (e.g. `02 BRONX`). | | low |
| `council_district` | INTEGER | NYC City Council district number. | | low |
| `police_precinct` | TEXT | NYPD precinct number. | | low |
| `bbl` | TEXT | Borough-Block-Lot building identifier. | | medium |
| `borough` | TEXT | One of `Bronx`, `Brooklyn`, `Manhattan`, `Queens`, `Staten Island`. | Cleaned to Title Case. | < 0.2 |
| `x_coordinate_state_plane` | REAL | NY State Plane easting (ft). | NAD83. | medium |
| `y_coordinate_state_plane` | REAL | NY State Plane northing (ft). | NAD83. | medium |
| `open_data_channel_type` | TEXT | Source channel: `PHONE`, `ONLINE`, `MOBILE`, `OTHER`, `UNKNOWN`. | | < 0.1 |
| `park_facility_name` | TEXT | NYC Parks facility name. | Mostly `Unspecified`. | low text but mostly placeholder |
| `park_borough` | TEXT | Borough of park, if applicable. | Often duplicates `borough`. | low |
| `vehicle_type` | TEXT | DOT/TLC vehicle type. | Mostly null. | ~94% |
| `taxi_company_borough` | TEXT | Taxi base borough. | Mostly null. | ~99% |
| `taxi_pick_up_location` | TEXT | Taxi pickup location. | Mostly null. | ~99% |
| `bridge_highway_name` | TEXT | DOT bridge/highway name. | Mostly null. | ~99% |
| `bridge_highway_direction` | TEXT | Direction (N/S/E/W). | Mostly null. | ~99% |
| `road_ramp` | TEXT | Roadway/ramp section. | Mostly null. | ~99% |
| `bridge_highway_segment` | TEXT | Bridge segment id. | Mostly null. | ~99% |
| `latitude` | REAL | WGS84 latitude. | | ~3% |
| `longitude` | REAL | WGS84 longitude. | | ~3% |
| `location` | TEXT | `(lat, lon)` tuple as text. | Redundant with `latitude`/`longitude`. | ~3% |
| `resolution_hours` | REAL | Derived: `(closed_date - created_date)` in hours. | Negative or huge values are data quality red flags. | depends on `closed_date` |
| `is_resolved` | INTEGER | Derived: 1 if `status IN ('Closed','Resolved')` else 0. | Boolean stored as 0/1 for SQLite. | 0.0 |

## Attribution

Data is provided by the City of New York via NYC Open Data and is freely
redistributable. When citing, please credit
**"City of New York / NYC Open Data — 311 Service Requests"**.
