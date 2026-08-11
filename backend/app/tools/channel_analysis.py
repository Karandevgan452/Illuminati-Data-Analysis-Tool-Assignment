"""Channel analysis tool for Q3 sales channel performance."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service


class ChannelMetric(BaseModel):
    """Metrics breakdown per sales channel."""
    channel: str
    revenue: float
    orders: int
    aov: float
    revenue_share_pct: float


class ChannelPerformanceResult(BaseModel):
    """Structured result for channel performance analysis."""
    channels: list[ChannelMetric] = Field(default_factory=list)
    total_revenue: float
    total_orders: int


def get_channel_performance(
    start_date: str | None = None,
    end_date: str | None = None,
    db: DuckDBService | None = None,
) -> ChannelPerformanceResult:
    """Calculates revenue, orders, AOV, and revenue share across sales channels."""
    if db is None:
        db = get_duckdb_service()

    where_clause = ""
    params = []
    if start_date and end_date:
        where_clause = "WHERE ORDER_DATETIME >= ? AND ORDER_DATETIME <= ?"
        params = [f"{start_date} 00:00:00", f"{end_date} 23:59:59"]

    sql = f"""
        SELECT
            CHANNEL,
            ROUND(CAST(SUM(NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT ORDER_ID) AS orders,
            ROUND(CAST(SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID) AS NUMERIC), 4) AS aov
        FROM Orders
        {where_clause}
        GROUP BY CHANNEL
        ORDER BY CHANNEL ASC
    """
    rows = db.query_dicts(sql, params)

    total_revenue = sum(r["revenue"] for r in rows)
    total_orders = sum(r["orders"] for r in rows)

    channel_metrics = []
    for r in rows:
        rev = float(r["revenue"])
        share = round((rev / total_revenue * 100.0), 2) if total_revenue > 0 else 0.0
        channel_metrics.append(
            ChannelMetric(
                channel=r["CHANNEL"],
                revenue=rev,
                orders=int(r["orders"]),
                aov=float(r["aov"]),
                revenue_share_pct=share,
            )
        )

    return ChannelPerformanceResult(
        channels=channel_metrics,
        total_revenue=round(total_revenue, 2),
        total_orders=total_orders,
    )
