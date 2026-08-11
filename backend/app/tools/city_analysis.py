"""City revenue trend and city decline tool for Q5 analysis."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service
from app.analytics.period_resolver import resolve_last_3_calendar_months


class CityMonthlyRevenue(BaseModel):
    """Monthly revenue entry for a city."""
    month: str
    revenue: float
    orders: int


class CityTrendMetric(BaseModel):
    """City performance trend entry across the 3 months."""
    city: str
    monthly_series: list[CityMonthlyRevenue] = Field(default_factory=list)
    may_revenue: float
    july_revenue: float
    pct_change: float
    is_declining: bool


class CityRevenueTrendResult(BaseModel):
    """Structured result for city revenue trends and decline classification."""
    period_start: str
    period_end: str
    cities: list[CityTrendMetric] = Field(default_factory=list)
    declining_cities: list[CityTrendMetric] = Field(default_factory=list)
    growing_cities: list[CityTrendMetric] = Field(default_factory=list)


def get_city_revenue_trends(db: DuckDBService | None = None) -> CityRevenueTrendResult:
    """Calculates monthly revenue trends per city for the last 3 complete calendar months and classifies declining cities."""
    if db is None:
        db = get_duckdb_service()

    period = resolve_last_3_calendar_months(db)

    sql = """
        SELECT
            s.CITY,
            STRFTIME(o.ORDER_DATETIME, '%Y-%m') AS month_str,
            ROUND(CAST(SUM(o.NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT o.ORDER_ID) AS orders
        FROM Orders o
        JOIN Store_Master s ON o.STORE_ID = s.STORE_ID
        WHERE o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?
        GROUP BY s.CITY, month_str
        ORDER BY s.CITY ASC, month_str ASC
    """
    rows = db.query_dicts(sql, [f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"])

    city_data: dict[str, dict[str, tuple[float, int]]] = {}
    for r in rows:
        city = r["CITY"]
        m_str = r["month_str"]
        rev = float(r["revenue"])
        ords = int(r["orders"])
        if city not in city_data:
            city_data[city] = {}
        city_data[city][m_str] = (rev, ords)

    all_cities: list[CityTrendMetric] = []
    declining: list[CityTrendMetric] = []
    growing: list[CityTrendMetric] = []

    m_start = period.months[0]  # "2026-05"
    m_end = period.months[-1]   # "2026-07"

    for city in sorted(city_data.keys()):
        months_dict = city_data[city]
        series = [
            CityMonthlyRevenue(
                month=m,
                revenue=months_dict.get(m, (0.0, 0))[0],
                orders=months_dict.get(m, (0.0, 0))[1],
            )
            for m in period.months
        ]

        may_rev = months_dict.get(m_start, (0.0, 0))[0]
        july_rev = months_dict.get(m_end, (0.0, 0))[0]

        pct_change = round(((july_rev - may_rev) / may_rev * 100.0), 4) if may_rev > 0 else 0.0
        is_declining = july_rev < may_rev

        metric = CityTrendMetric(
            city=city,
            monthly_series=series,
            may_revenue=may_rev,
            july_revenue=july_rev,
            pct_change=pct_change,
            is_declining=is_declining,
        )

        all_cities.append(metric)
        if is_declining:
            declining.append(metric)
        else:
            growing.append(metric)

    return CityRevenueTrendResult(
        period_start=period.start_month,
        period_end=period.end_month,
        cities=all_cities,
        declining_cities=declining,
        growing_cities=growing,
    )
