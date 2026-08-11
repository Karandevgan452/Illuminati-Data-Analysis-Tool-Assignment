import pytest
from app.analytics.duckdb_service import get_duckdb_service
from app.analytics.period_resolver import get_max_dataset_date, resolve_last_3_calendar_months
from app.analytics.metric_definitions import SQL_OVERALL_METRICS, SQL_OVERALL_METRICS_FILTERED


def test_max_dataset_date():
    """Verify max dataset date resolves to 2026-07-31."""
    db = get_duckdb_service()
    max_dt = get_max_dataset_date(db)
    assert max_dt.strftime("%Y-%m-%d") == "2026-07-31"


def test_resolve_last_3_calendar_months():
    """Verify last 3 calendar months resolves to May, June, July 2026."""
    db = get_duckdb_service()
    period = resolve_last_3_calendar_months(db)

    assert period.start_month == "2026-05"
    assert period.end_month == "2026-07"
    assert period.months == ["2026-05", "2026-06", "2026-07"]
    assert period.start_date == "2026-05-01"
    assert period.end_date == "2026-07-31"


def test_full_dataset_regression_baseline():
    """Verify regression baseline for full dataset (Section 18 of PLAN.md).

    Expected:
    Revenue: 13,612,030.05
    Orders: 20,000
    AOV: 680.6015025
    """
    db = get_duckdb_service()
    row = db.query_one(SQL_OVERALL_METRICS)
    assert row is not None

    total_revenue, total_orders, avg_order_value = row
    assert float(total_revenue) == pytest.approx(13612030.05, abs=0.01)
    assert int(total_orders) == 20000
    assert float(avg_order_value) == pytest.approx(680.6015025, abs=0.01)


def test_last_3_months_regression_baseline():
    """Verify regression baseline for last 3 calendar months (May-Jul 2026).

    Expected:
    Revenue: 3,356,930.68
    Orders: 4,930
    AOV: 680.9190020
    """
    db = get_duckdb_service()
    period = resolve_last_3_calendar_months(db)

    # Filter with start_date 2026-05-01 00:00:00 and end_date 2026-07-31 23:59:59
    row = db.query_one(
        SQL_OVERALL_METRICS_FILTERED,
        ["2026-05-01 00:00:00", "2026-07-31 23:59:59"]
    )
    assert row is not None

    total_revenue, total_orders, avg_order_value = row
    assert float(total_revenue) == pytest.approx(3356930.68, abs=0.01)
    assert int(total_orders) == 4930
    assert float(avg_order_value) == pytest.approx(680.9190020, abs=0.01)
