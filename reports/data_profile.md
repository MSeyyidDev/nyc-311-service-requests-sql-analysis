# Data Profile

- **Rows**: 1,000
- **Columns**: 44

## Per-column summary

| Column | Dtype | Null % | Distinct | Top values |
|---|---|---:|---:|---|
| `unique_key` | int64 | 0.0 | 1,000 | 68885243 (1), 68923337 (1), 68929859 (1) |
| `created_date` | object | 0.0 | 994 | 2026-05-07T18:16:41.000 (2), 2026-05-07T07:21:52.000 (2), 2026-05-05T13:25:37.000 (2) |
| `closed_date` | object | 30.3 | 682 | 2026-05-08T00:00:00.000 (6), 2026-05-06T00:00:00.000 (5), 2026-05-07T00:00:00.000 (3) |
| `agency` | object | 0.0 | 12 | NYPD (450), HPD (172), DSNY (94) |
| `agency_name` | object | 0.0 | 12 | New York City Police Department (450), Department of Housing Preservation and Development (172), Department of Sanitation (94) |
| `complaint_type` | object | 0.0 | 94 | Illegal Parking (175), Noise - Residential (77), Noise - Street/Sidewalk (48) |
| `descriptor` | object | 2.1 | 217 | Loud Music/Party (98), Blocked Hydrant (44), Posted Parking Sign Violation (38) |
| `descriptor_2` | object | 64.0 | 148 | NO HOT WATER (13), ROACHES (13), Littering (13) |
| `location_type` | object | 14.0 | 35 | Street/Sidewalk (330), RESIDENTIAL BUILDING (172), Street (104) |
| `incident_zip` | float64 | 1.3 | 168 | 11201.0 (20), 11238.0 (19), 11216.0 (17) |
| `incident_address` | object | 3.7 | 929 | 5-47 50 AVENUE (4), JOHN F KENNEDY AIRPORT (3), 34-16 ASTORIA BLVD SOUTH (2) |
| `street_name` | object | 3.7 | 714 | BROADWAY (15), GRAND CONCOURSE (8), GREENE AVENUE (7) |
| `cross_street_1` | object | 25.8 | 574 | BROADWAY (7), BEND (6), ADAM CLAYTON POWELL JR BOULEVARD (5) |
| `cross_street_2` | object | 25.9 | 557 | DEAD END (8), BROADWAY (7), MANHATTAN AVENUE (6) |
| `intersection_street_1` | object | 30.1 | 531 | BROADWAY (8), ADAM CLAYTON POWELL JR BOULEVARD (5), AMSTERDAM AVENUE (5) |
| `intersection_street_2` | object | 30.1 | 519 | BROADWAY (6), DEAD END (6), MANHATTAN AVENUE (6) |
| `address_type` | object | 0.7 | 5 | ADDRESS (889), INTERSECTION (76), BLOCKFACE (16) |
| `city` | object | 6.0 | 38 | BROOKLYN (330), NEW YORK (199), BRONX (144) |
| `landmark` | object | 37.6 | 470 | BROADWAY (10), GREENE AVENUE (6), GRAND CONCOURSE (5) |
| `facility_type` | object | 99.6 | 1 | DSNY Garage (4) |
| `status` | object | 0.0 | 6 | Closed (673), Open (195), In Progress (125) |
| `due_date` | float64 | 100.0 | 0 |  |
| `resolution_description` | object | 13.3 | 115 | The following complaint conditions are still open. HPD has already attempted to notify the property owner that the condition exists; the tenant should provide access for the owner to make the repair.  HPD may attempt to contact the tenant by phone to verify the correction of the condition or an HPD Inspector may attempt to conduct an inspection. (122), The New York City Police Department responded to the complaint and their investigation determined that no criminal violation existed. The condition was corrected without the need to issue a summons or effect an arrest. If the problem persists, please contact 311 to create another complaint. If possible, provide contact information so responding officers may reach out to you for more details. If necessary, your complaint may be referred to your local precinct's special operations units (Quality of Life, etc.). Thank you for your attention to this matter. We count on New Yorkers like yourself to maintain a safe City, so please let us know if you see other conditions that require our attention. (121), The New York City Police Department responded to the complaint and with the information available observed no evidence of a criminal violation at that time. If the problem persists, please contact 311 to create another complaint. If possible, provide contact information so responding officers may reach out to you for more details. If necessary, your complaint may be referred to your local precinct's special operations units (Quality of Life, etc.). We count on New Yorkers like yourself to maintain a safe City, so please let us know if you see other conditions that require our attention. (103) |
| `resolution_action_updated_date` | object | 12.1 | 689 | 2026-05-08T00:00:00.000 (47), 2026-05-06T00:00:00.000 (45), 2026-05-05T00:00:00.000 (38) |
| `community_board` | object | 0.0 | 66 | 02 BROOKLYN (37), 12 MANHATTAN (34), 01 BROOKLYN (33) |
| `council_district` | float64 | 2.8 | 51 | 35.0 (41), 1.0 (35), 10.0 (35) |
| `police_precinct` | object | 0.0 | 78 | Precinct 107 (27), Precinct 114 (24), Unspecified (23) |
| `bbl` | float64 | 12.2 | 840 | 4000320006.0 (4), 1010700005.0 (3), 4142600001.0 (3) |
| `borough` | object | 0.0 | 6 | BROOKLYN (341), QUEENS (244), MANHATTAN (222) |
| `x_coordinate_state_plane` | float64 | 2.3 | 936 | 996424.0 (4), 1005104.0 (3), 1043001.0 (3) |
| `y_coordinate_state_plane` | float64 | 2.3 | 936 | 210017.0 (4), 175548.0 (3), 205328.0 (3) |
| `open_data_channel_type` | object | 0.0 | 4 | ONLINE (452), PHONE (251), MOBILE (202) |
| `park_facility_name` | object | 0.3 | 1 | Unspecified (997) |
| `park_borough` | object | 0.0 | 6 | BROOKLYN (341), QUEENS (244), MANHATTAN (222) |
| `vehicle_type` | object | 93.3 | 5 | Car (35), SUV (14), Other (13) |
| `taxi_company_borough` | object | 99.7 | 2 | QUEENS (2), BRONX (1) |
| `taxi_pick_up_location` | object | 98.9 | 9 | JOHN F KENNEDY AIRPORT, QUEENS (JAMAICA) ,NY, 11430 (3), 323 3 AVENUE, MANHATTAN (NEW YORK), NY, 10010 (1), 50 TRINITY PLACE, MANHATTAN (NEW YORK), NY, 10006 (1) |
| `bridge_highway_name` | object | 99.3 | 7 | Kosciuszko Br - BQE (1), 6 (1), Belt Pkwy (1) |
| `bridge_highway_direction` | object | 99.6 | 4 | Queens Bound (1), East/Queens Bound (1), South/JFK Airport Bound (1) |
| `road_ramp` | object | 99.6 | 2 | Ramp (2), Roadway (2) |
| `bridge_highway_segment` | object | 99.3 | 6 | Mezzanine (2), Ramp (1), 65 St - 67 St (Exit 1) (1) |
| `latitude` | float64 | 2.3 | 942 | 40.74311637505655 (4), 40.64832048620134 (3), 40.61243743614641 (2) |
| `longitude` | float64 | 2.3 | 942 | -73.95606663802941 (4), -73.78828125130184 (3), -73.9901204779832 (2) |
| `location` | object | 2.3 | 942 | POINT (-73.956066638029 40.743116375057) (4), POINT (-73.788281251302 40.648320486201) (3), POINT (-73.990120477983 40.612437436146) (2) |
