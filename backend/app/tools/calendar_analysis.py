"""Calendar performance tool for Q6 (Weekend/Weekday) and Q7 (Festive) analysis."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service


class DayTypeMetric(BaseModel):
    """Metrics for Weekend vs Weekday performance."""
    day_type: str
    revenue: float
    orders: int
    aov: float
    total_days: int
    avg_daily_revenue: float
    avg_daily_orders: float


class WeekendWeekdayResult(BaseModel):
    """Structured result for weekend vs weekday comparison."""
    weekday: DayTypeMetric
    weekend: DayTypeMetric
    revenue_diff: float
    orders_diff: float
    aov_diff: float


class FestiveMetric(BaseModel):
    """Metrics for a specific festive period (Normal, Pujo, Diwali, New Year)."""
    festive_period: str
    revenue: float
    orders: int
    aov: float
    total_days: int
    avg_daily_revenue: float
    avg_daily_orders: float


class FestivePerformanceResult(BaseModel):
    """Structured result for festive period analysis."""
    festive_periods: list[FestiveMetric] = Field(default_factory=list)
    normal_baseline: FestiveMetric | None = None


def get_weekend_weekday_performance(
    start_date: str | None = None,
    end_date: str | None = None,
    db: DuckDBService | None = None,
) -> WeekendWeekdayResult:
    """Calculates revenue, orders, AOV, and daily averages for Weekend vs Weekday using Calendar.DAY_TYPE."""
    if db is None:
        db = get_duckdb_service()

    where_clause = ""
    params = []
    if start_date and end_date:
        where_clause = "WHERE o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?"
        params = [f"{start_date} 00:00:00", f"{end_date} 23:59:59"]

    sql = f"""
        SELECT
            c.DAY_TYPE,
            ROUND(CAST(SUM(o.NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT o.ORDER_ID) AS orders,
            ROUND(CAST(SUM(o.NET_REVENUE) / COUNT(DISTINCT o.ORDER_ID) AS NUMERIC), 4) AS aov,
            COUNT(DISTINCT c.DATE_STR) AS total_days
        FROM Orders o
        JOIN Calendar c ON o.ORDER_DATE = c.DATE_STR
        {where_clause}
        GROUP BY c.DAY_TYPE
    """
    rows = db.query_dicts(sql, params)

    metrics_by_type: dict[str, DayTypeMetric] = {}
    for r in rows:
        dtype = r["DAY_TYPE"]
        rev = float(r["revenue"])
        ords = int(r["orders"])
        aov_val = float(r["aov"])
        days = int(r["total_days"])
        avg_daily_rev = round(rev / days, 2) if days > 0 else 0.0
        avg_daily_ords = round(ords / days, 2) if days > 0 else 0.0

        metrics_by_type[dtype] = DayTypeMetric(
            day_type=dtype,
            revenue=rev,
            orders=ords,
            aov=aov_val,
            total_days=days,
            avg_daily_revenue=avg_daily_rev,
            avg_daily_orders=avg_daily_ords,
        )

    weekday_metric = metrics_by_type.get(
        "Weekday",
        DayTypeMetric(
            day_type="Weekday", revenue=0.0, orders=0, aov=0.0, total_days=0, avg_daily_revenue=0.0, avg_daily_orders=0.0
        ),
    )
    weekend_metric = metrics_by_type.get(
        "Weekend",
        DayTypeMetric(
            day_type="Weekend", revenue=0.0, orders=0, aov=0.0, total_days=0, avg_daily_revenue=0.0, avg_daily_orders=0.0
        ),
    )

    return WeekendWeekdayResult(
        weekday=weekday_metric,
        weekend=weekend_metric,
        revenue_diff=round(weekend_metric.revenue - weekday_metric.revenue, 2),
        orders_diff=weekend_metric.orders - weekday_metric.orders,
        aov_diff=round(weekend_metric.aov - weekday_metric.aov, 4),
    )


def get_festive_performance(
    start_date: str | None = None,
    end_date: str | None = None,
    db: DuckDBService | None = None,
) -> FestivePerformanceResult:
    """Calculates performance across Festive Periods (Normal, Pujo, Diwali, New Year) using Calendar.FESTIVE_PERIOD."""
    if db is None:
        db = get_duckdb_service()

    where_clause = ""
    params = []
    if start_date and end_date:
        where_clause = "WHERE o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?"
        params = [f"{start_date} 00:00:00", f"{end_date} 23:59:59"]

    sql = f"""
        SELECT
            c.FESTIVE_PERIOD,
            ROUND(CAST(SUM(o.NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT o.ORDER_ID) AS orders,
            ROUND(CAST(SUM(o.NET_REVENUE) / COUNT(DISTINCT o.ORDER_ID) AS NUMERIC), 4) AS aov,
            COUNT(DISTINCT c.DATE_STR) AS total_days
        FROM Orders o
        JOIN Calendar c ON o.ORDER_DATE = c.DATE_STR
        {where_clause}
        GROUP BY c.FESTIVE_PERIOD
        ORDER BY revenue DESC
    """
    rows = db.query_dicts(sql, params)

    festive_metrics: list[FestiveMetric] = []
    normal_baseline: FestiveMetric | None = None

    for r in rows:
        fperiod = r["FESTIVE_PERIOD"]
        rev = float(r["revenue"])
        ords = int(r["orders"])
        aov_val = float(r["aov"])
        days = int(r["total_days"])
        avg_daily_rev = round(rev / days, 2) if days > 0 else 0.0
        avg_daily_ords = round(ords / days, 2) if days > 0 else 0.0

        metric = FestiveMetric(
            festive_period=fperiod,
            revenue=rev,
            orders=ords,
            aov=aov_val,
            total_days=days,
            avg_daily_revenue=avg_daily_rev,
            avg_daily_orders=avg_daily_ords,
        )
        festive_metrics.append(metric)

        if fperiod == "Normal":
            normal_baseline = metric

    return FestivePerformanceResult(
        festive_periods=festive_metrics,
        normal_baseline=normal_baseline,
    )
