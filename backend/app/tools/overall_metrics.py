"""Overall metrics analytical tool for Q1 analysis."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service
from app.analytics.period_resolver import resolve_last_3_calendar_months


class MonthlyMetric(BaseModel):
    """Monthly broken-down metric entry."""
    month: str
    revenue: float
    orders: int
    aov: float


class OverallMetricsResult(BaseModel):
    """Structured response for overall 3-month metrics."""
    period_start: str
    period_end: str
    total_revenue: float
    total_orders: int
    avg_order_value: float
    monthly_breakdown: list[MonthlyMetric] = Field(default_factory=list)


def get_last_3_month_metrics(db: DuckDBService | None = None) -> OverallMetricsResult:
    """Calculates total revenue, order count, AOV, and monthly breakdown for the last 3 complete calendar months."""
    if db is None:
        db = get_duckdb_service()

    period = resolve_last_3_calendar_months(db)

    # 1. Total metrics for last 3 months
    sql_total = """
        SELECT
            ROUND(CAST(SUM(NET_REVENUE) AS NUMERIC), 2) AS total_revenue,
            COUNT(DISTINCT ORDER_ID) AS total_orders,
            ROUND(CAST(SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID) AS NUMERIC), 7) AS avg_order_value
        FROM Orders
        WHERE ORDER_DATETIME >= ? AND ORDER_DATETIME <= ?
    """
    row = db.query_one(sql_total, [f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"])

    total_revenue = float(row[0]) if row and row[0] is not None else 0.0
    total_orders = int(row[1]) if row and row[1] is not None else 0
    aov = float(row[2]) if row and row[2] is not None else 0.0

    # 2. Monthly breakdown
    sql_monthly = """
        SELECT
            STRFTIME(ORDER_DATETIME, '%Y-%m') AS month_str,
            ROUND(CAST(SUM(NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT ORDER_ID) AS orders,
            ROUND(CAST(SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID) AS NUMERIC), 4) AS aov
        FROM Orders
        WHERE ORDER_DATETIME >= ? AND ORDER_DATETIME <= ?
        GROUP BY month_str
        ORDER BY month_str ASC
    """
    monthly_rows = db.query_dicts(sql_monthly, [f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"])

    breakdown = [
        MonthlyMetric(
            month=r["month_str"],
            revenue=float(r["revenue"]),
            orders=int(r["orders"]),
            aov=float(r["aov"]),
        )
        for r in monthly_rows
    ]

    return OverallMetricsResult(
        period_start=period.start_month,
        period_end=period.end_month,
        total_revenue=total_revenue,
        total_orders=total_orders,
        avg_order_value=aov,
        monthly_breakdown=breakdown,
    )
