"""Unit tests for clean_data, validate_data, and SQL parsing."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from src.clean_data import clean
from src.db import execute_ddl, execute_sql_file, load_sqlite, parse_named_queries
from src.validate_data import (
    check_closed_before_created,
    check_duplicate_unique_keys,
    check_future_dated,
    check_geo_outliers,
    check_invalid_borough,
    check_invalid_status,
    check_resolution_outliers,
    run_all,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_CSV = REPO_ROOT / "data" / "sample" / "nyc_311_sample.csv"
SQL_DIR = REPO_ROOT / "sql"


@pytest.fixture
def fixture_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "unique_key": ["1", "2", "3", "4", "4"],  # one duplicate
            "created_date": [
                "2024-01-01 10:00:00",
                "2024-01-02 10:00:00",
                "2024-01-03 10:00:00",
                "2030-01-01 10:00:00",  # future
                "2024-01-05 10:00:00",
            ],
            "closed_date": [
                "2024-01-01 12:00:00",
                "2023-12-31 09:00:00",  # closed before created
                None,
                None,
                "2024-01-05 11:00:00",
            ],
            "status": ["Closed", "Closed", "Open", "INVALID_STATUS", "Closed"],
            "borough": ["BROOKLYN", "queens", "Mars", "Manhattan", "  Bronx "],
            "complaint_type": ["Noise", "Noise", "Heat", "Heat", "Noise"],
            "agency": ["NYPD", "NYPD", "HPD", "HPD", "NYPD"],
            "agency_name": ["NYPD", "NYPD", "HPD", "HPD", "NYPD"],
            "latitude": [40.7, 40.6, 40.5, 50.0, 40.65],  # one outside box
            "longitude": [-74.0, -73.9, -74.1, -73.9, -73.95],
        }
    )


# -------------------- clean_data tests --------------------


def test_clean_parses_dates(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    assert pd.api.types.is_datetime64_any_dtype(out["created_date"])
    assert pd.api.types.is_datetime64_any_dtype(out["closed_date"])


def test_clean_normalizes_borough_casing(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    boroughs = set(out["borough"].dropna().tolist())
    assert "Brooklyn" in boroughs
    assert "Queens" in boroughs
    assert "Bronx" in boroughs  # whitespace stripped + title cased
    # "Mars" remains because we only normalize casing, not validate
    assert "Mars" in boroughs


def test_clean_derives_resolution_hours(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    assert "resolution_hours" in out.columns
    # Row 0: 12:00 - 10:00 = 2 hours
    assert out.loc[0, "resolution_hours"] == pytest.approx(2.0)
    # Row 1: closed before created -> negative
    assert out.loc[1, "resolution_hours"] < 0
    # Row 2: closed_date is NaT -> NaN
    assert pd.isna(out.loc[2, "resolution_hours"])


def test_clean_derives_is_resolved(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    assert out["is_resolved"].dtype == bool
    assert out.loc[0, "is_resolved"] is True or out.loc[0, "is_resolved"] == True  # noqa: E712
    assert out.loc[2, "is_resolved"] == False  # noqa: E712


def test_clean_strips_whitespace(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    # The "  Bronx " became "Bronx" (also through title-casing)
    assert "Bronx" in out["borough"].dropna().tolist()


def test_clean_handles_empty_dataframe() -> None:
    empty = pd.DataFrame()
    out = clean(empty)
    assert out.empty


# -------------------- validate_data tests --------------------


def test_detects_closed_before_created(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issue = check_closed_before_created(out)
    assert issue["count"] == 1
    assert issue["severity"] == "high"


def test_detects_invalid_borough(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issue = check_invalid_borough(out)
    assert issue["count"] == 1  # "Mars"


def test_detects_future_dates(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issue = check_future_dated(out, now=pd.Timestamp("2025-01-01"))
    assert issue["count"] == 1  # 2030 row


def test_detects_invalid_status(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issue = check_invalid_status(out)
    assert issue["count"] == 1  # "INVALID_STATUS"


def test_detects_duplicate_unique_keys(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issue = check_duplicate_unique_keys(out)
    assert issue["count"] == 2  # both rows with key "4"


def test_detects_geo_outliers(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issue = check_geo_outliers(out)
    assert issue["count"] == 1  # lat=50 row


def test_detects_resolution_outliers() -> None:
    df = pd.DataFrame(
        {
            "resolution_hours": [-5.0, 1.0, 100.0, 24 * 366.0],  # 2 outliers
        }
    )
    issue = check_resolution_outliers(df)
    assert issue["count"] == 2


def test_run_all_returns_seven_rules(fixture_df: pd.DataFrame) -> None:
    out = clean(fixture_df)
    issues = run_all(out, now=pd.Timestamp("2025-01-01"))
    assert len(issues) == 7
    assert all("rule" in i for i in issues)


# -------------------- SQL tests --------------------


def test_named_queries_parse() -> None:
    qc = (SQL_DIR / "quality_checks.sql").read_text(encoding="utf-8")
    aq = (SQL_DIR / "analysis_queries.sql").read_text(encoding="utf-8")
    qc_pairs = parse_named_queries(qc)
    aq_pairs = parse_named_queries(aq)
    assert len(qc_pairs) >= 10
    assert len(aq_pairs) >= 10
    qc_names = {n for n, _ in qc_pairs}
    assert {"qc_total_rows", "qc_closed_before_created", "qc_geo_outliers"} <= qc_names
    aq_names = {n for n, _ in aq_pairs}
    assert {
        "top_complaint_types",
        "requests_by_borough",
        "requests_by_agency",
    } <= aq_names


def test_quality_check_queries_execute_against_sample(tmp_path: Path) -> None:
    db_path = tmp_path / "test.db"
    load_sqlite(SAMPLE_CSV, db_path)
    # Add the derived columns the SQL expects
    with sqlite3.connect(str(db_path)) as conn:
        cur = conn.cursor()
        cur.execute(
            "ALTER TABLE service_requests ADD COLUMN resolution_hours REAL;"
        )
        cur.execute(
            "ALTER TABLE service_requests ADD COLUMN is_resolved INTEGER;"
        )
        cur.execute(
            "UPDATE service_requests SET is_resolved = "
            "CASE WHEN status IN ('Closed','Resolved') THEN 1 ELSE 0 END;"
        )
        cur.execute(
            "UPDATE service_requests SET resolution_hours = "
            "(julianday(closed_date) - julianday(created_date)) * 24.0 "
            "WHERE created_date IS NOT NULL AND closed_date IS NOT NULL;"
        )
        conn.commit()
    seen = list(execute_sql_file(db_path, SQL_DIR / "quality_checks.sql"))
    # No "error" key in any returned df
    assert len(seen) >= 10
    for name, df in seen:
        assert "error" not in df.columns, f"query {name} failed: {df.to_dict()}"


def test_analysis_queries_execute_against_sample(tmp_path: Path) -> None:
    db_path = tmp_path / "test.db"
    load_sqlite(SAMPLE_CSV, db_path)
    with sqlite3.connect(str(db_path)) as conn:
        cur = conn.cursor()
        cur.execute("ALTER TABLE service_requests ADD COLUMN resolution_hours REAL;")
        cur.execute("ALTER TABLE service_requests ADD COLUMN is_resolved INTEGER;")
        cur.execute(
            "UPDATE service_requests SET is_resolved = "
            "CASE WHEN status IN ('Closed','Resolved') THEN 1 ELSE 0 END;"
        )
        cur.execute(
            "UPDATE service_requests SET resolution_hours = "
            "(julianday(closed_date) - julianday(created_date)) * 24.0 "
            "WHERE created_date IS NOT NULL AND closed_date IS NOT NULL;"
        )
        conn.commit()
    seen = list(execute_sql_file(db_path, SQL_DIR / "analysis_queries.sql"))
    assert len(seen) >= 10
    for name, df in seen:
        assert "error" not in df.columns, f"query {name} failed: {df.to_dict()}"


def test_create_tables_ddl_runs(tmp_path: Path) -> None:
    db_path = tmp_path / "ddl.db"
    execute_ddl(db_path, SQL_DIR / "create_tables.sql")
    with sqlite3.connect(str(db_path)) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='service_requests';"
        ).fetchall()
    assert rows == [("service_requests",)]


# -------------------- end-to-end smoke test --------------------


def test_pipeline_smoke_on_sample() -> None:
    """Load the committed sample, clean it, validate it; everything should pass."""
    df_raw = pd.read_csv(SAMPLE_CSV, low_memory=False)
    cleaned = clean(df_raw)
    assert len(cleaned) > 0
    assert "resolution_hours" in cleaned.columns
    issues = run_all(cleaned)
    # Each issue has count >= 0
    for issue in issues:
        assert issue["count"] >= 0
