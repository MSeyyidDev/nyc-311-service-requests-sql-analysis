-- ===================================================================
-- DDL for the service_requests table that mirrors the cleaned CSV
-- schema. SQLite is permissive about types; we still declare them
-- explicitly for documentation and so other engines (Postgres, DuckDB)
-- can re-use this file with minimal edits.
-- ===================================================================

DROP TABLE IF EXISTS service_requests;

CREATE TABLE service_requests (
    unique_key                       TEXT PRIMARY KEY,
    created_date                     TEXT,           -- ISO 8601 (YYYY-MM-DD HH:MM:SS)
    closed_date                      TEXT,
    agency                           TEXT,
    agency_name                      TEXT,
    complaint_type                   TEXT,
    descriptor                       TEXT,
    location_type                    TEXT,
    incident_zip                     TEXT,
    incident_address                 TEXT,
    street_name                      TEXT,
    cross_street_1                   TEXT,
    cross_street_2                   TEXT,
    intersection_street_1            TEXT,
    intersection_street_2            TEXT,
    address_type                     TEXT,
    city                             TEXT,
    landmark                         TEXT,
    facility_type                    TEXT,
    status                           TEXT,
    due_date                         TEXT,
    resolution_description           TEXT,
    resolution_action_updated_date   TEXT,
    community_board                  TEXT,
    bbl                              TEXT,
    borough                          TEXT,
    x_coordinate_state_plane         REAL,
    y_coordinate_state_plane         REAL,
    open_data_channel_type           TEXT,
    park_facility_name               TEXT,
    park_borough                     TEXT,
    vehicle_type                     TEXT,
    taxi_company_borough             TEXT,
    taxi_pick_up_location            TEXT,
    bridge_highway_name              TEXT,
    bridge_highway_direction         TEXT,
    road_ramp                        TEXT,
    bridge_highway_segment           TEXT,
    latitude                         REAL,
    longitude                        REAL,
    location                         TEXT,
    resolution_hours                 REAL,
    is_resolved                      INTEGER         -- 0/1 boolean
);

CREATE INDEX IF NOT EXISTS idx_sr_status     ON service_requests(status);
CREATE INDEX IF NOT EXISTS idx_sr_borough    ON service_requests(borough);
CREATE INDEX IF NOT EXISTS idx_sr_agency     ON service_requests(agency);
CREATE INDEX IF NOT EXISTS idx_sr_complaint  ON service_requests(complaint_type);
CREATE INDEX IF NOT EXISTS idx_sr_created    ON service_requests(created_date);
