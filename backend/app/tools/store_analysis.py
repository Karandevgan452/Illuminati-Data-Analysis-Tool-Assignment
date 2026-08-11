"""Store ranking and store analytics tool for Q2 analysis."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service


class StoreMetric(BaseModel):
    """Store performance metric entry."""
    store_id: str
    store_name: str
    city: str
    revenue: float
    orders: int
    aov: float


class StoreRankingResult(BaseModel):
    """Structured response containing top and bottom store rankings."""
    top_stores: list[StoreMetric] = Field(default_factory=list)
    bottom_stores: list[StoreMetric] = Field(default_factory=list)


def get_store_rankings(
    limit: int = 5,
    start_date: str | None = None,
    end_date: str | None = None,
    db: DuckDBService | None = None,
) -> StoreRankingResult:
    """Returns top N and bottom N stores ranked by revenue."""
    if db is None:
        db = get_duckdb_service()

    where_clause = ""
    params = []
    if start_date and end_date:
        where_clause = "WHERE o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?"
        params = [f"{start_date} 00:00:00", f"{end_date} 23:59:59"]

    sql_top = f"""
        SELECT
            o.STORE_ID,
            s.STORE_NAME,
            s.CITY,
            ROUND(CAST(SUM(o.NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT o.ORDER_ID) AS orders,
            ROUND(CAST(SUM(o.NET_REVENUE) / COUNT(DISTINCT o.ORDER_ID) AS NUMERIC), 4) AS aov
        FROM Orders o
        JOIN Store_Master s ON o.STORE_ID = s.STORE_ID
        {where_clause}
        GROUP BY o.STORE_ID, s.STORE_NAME, s.CITY
        ORDER BY revenue DESC
        LIMIT ?
    """

    sql_bottom = f"""
        SELECT
            o.STORE_ID,
            s.STORE_NAME,
            s.CITY,
            ROUND(CAST(SUM(o.NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT o.ORDER_ID) AS orders,
            ROUND(CAST(SUM(o.NET_REVENUE) / COUNT(DISTINCT o.ORDER_ID) AS NUMERIC), 4) AS aov
        FROM Orders o
        JOIN Store_Master s ON o.STORE_ID = s.STORE_ID
        {where_clause}
        GROUP BY o.STORE_ID, s.STORE_NAME, s.CITY
        ORDER BY revenue ASC
        LIMIT ?
    """

    top_rows = db.query_dicts(sql_top, params + [limit])
    bottom_rows = db.query_dicts(sql_bottom, params + [limit])

    top_stores = [
        StoreMetric(
            store_id=r["STORE_ID"],
            store_name=r["STORE_NAME"],
            city=r["CITY"],
            revenue=float(r["revenue"]),
            orders=int(r["orders"]),
            aov=float(r["aov"]),
        )
        for r in top_rows
    ]

    bottom_stores = [
        StoreMetric(
            store_id=r["STORE_ID"],
            store_name=r["STORE_NAME"],
            city=r["CITY"],
            revenue=float(r["revenue"]),
            orders=int(r["orders"]),
            aov=float(r["aov"]),
        )
        for r in bottom_rows
    ]

    return StoreRankingResult(top_stores=top_stores, bottom_stores=bottom_stores)
