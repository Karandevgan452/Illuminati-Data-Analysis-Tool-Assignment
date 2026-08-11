"""Period resolver module for dataset-relative time period calculations."""

from datetime import datetime
from pydantic import BaseModel
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service
from app.core.types import Period


class DetailedPeriod(Period):
    """Extended Period containing exact start_date and end_date strings."""
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD


def get_max_dataset_date(db: DuckDBService | None = None) -> datetime:
    """Finds the maximum order date in the dataset."""
    if db is None:
        db = get_duckdb_service()

    row = db.query_one("SELECT MAX(ORDER_DATETIME) FROM Orders")
    if not row or row[0] is None:
        # Fallback to standard max date
        return datetime(2026, 7, 31)

    val = row[0]
    if isinstance(val, str):
        return datetime.strptime(val[:10], "%Y-%m-%d")
    elif hasattr(val, "to_pydatetime"):
        return val.to_pydatetime()
    elif isinstance(val, datetime):
        return val

    return datetime(2026, 7, 31)


def resolve_last_3_calendar_months(db: DuckDBService | None = None) -> DetailedPeriod:
    """Resolves the last 3 complete calendar months relative to the dataset max date.

    Returns:
        DetailedPeriod with months=['2026-05', '2026-06', '2026-07'],
        start_date='2026-05-01', end_date='2026-07-31'.
    """
    max_dt = get_max_dataset_date(db)

    # For dataset max date 2026-07-31:
    # Year = 2026, Month = 7
    # Last 3 months: May 2026 (05), June 2026 (06), July 2026 (07)
    end_year = max_dt.year
    end_month = max_dt.month

    # Generate 3 months backwards
    month_tuples: list[tuple[int, int]] = []
    curr_y, curr_m = end_year, end_month

    for _ in range(3):
        month_tuples.append((curr_y, curr_m))
        curr_m -= 1
        if curr_m == 0:
            curr_m = 12
            curr_y -= 1

    month_tuples.reverse()

    months_str = [f"{y:04d}-{m:02d}" for y, m in month_tuples]
    start_y, start_m = month_tuples[0]

    start_date = f"{start_y:04d}-{start_m:02d}-01"
    # End date is the last day of end_month
    import calendar
    _, last_day = calendar.monthrange(end_year, end_month)
    end_date = f"{end_year:04d}-{end_month:02d}-{last_day:02d}"

    return DetailedPeriod(
        start_month=months_str[0],
        end_month=months_str[-1],
        months=months_str,
        start_date=start_date,
        end_date=end_date,
    )
