"""SKU and product performance analysis tool for Q4 analysis."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service


class SKUMetric(BaseModel):
    """Product SKU performance entry."""
    sku_id: str
    sku_name: str
    category: str
    quantity: int
    revenue: float


class SKUAnalysisResult(BaseModel):
    """Structured result for top SKUs by quantity and revenue."""
    top_by_quantity: list[SKUMetric] = Field(default_factory=list)
    top_by_revenue: list[SKUMetric] = Field(default_factory=list)


def get_top_skus(
    limit: int = 5,
    start_date: str | None = None,
    end_date: str | None = None,
    db: DuckDBService | None = None,
) -> SKUAnalysisResult:
    """Returns top N SKUs by quantity sold and top N SKUs by revenue using Order_Details and Product_Master."""
    if db is None:
        db = get_duckdb_service()

    where_clause = ""
    params = []
    if start_date and end_date:
        where_clause = "WHERE o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?"
        params = [f"{start_date} 00:00:00", f"{end_date} 23:59:59"]

    sql_by_qty = f"""
        SELECT
            d.SKU_ID,
            p.SKU_NAME,
            p.CATEGORY,
            SUM(d.QUANTITY) AS total_quantity,
            ROUND(CAST(SUM(d.LINE_NET_VALUE) AS NUMERIC), 2) AS total_revenue
        FROM Order_Details d
        JOIN Product_Master p ON d.SKU_ID = p.SKU_ID
        JOIN Orders o ON d.ORDER_ID = o.ORDER_ID
        {where_clause}
        GROUP BY d.SKU_ID, p.SKU_NAME, p.CATEGORY
        ORDER BY total_quantity DESC, total_revenue DESC
        LIMIT ?
    """

    sql_by_rev = f"""
        SELECT
            d.SKU_ID,
            p.SKU_NAME,
            p.CATEGORY,
            SUM(d.QUANTITY) AS total_quantity,
            ROUND(CAST(SUM(d.LINE_NET_VALUE) AS NUMERIC), 2) AS total_revenue
        FROM Order_Details d
        JOIN Product_Master p ON d.SKU_ID = p.SKU_ID
        JOIN Orders o ON d.ORDER_ID = o.ORDER_ID
        {where_clause}
        GROUP BY d.SKU_ID, p.SKU_NAME, p.CATEGORY
        ORDER BY total_revenue DESC, total_quantity DESC
        LIMIT ?
    """

    qty_rows = db.query_dicts(sql_by_qty, params + [limit])
    rev_rows = db.query_dicts(sql_by_rev, params + [limit])

    top_qty = [
        SKUMetric(
            sku_id=r["SKU_ID"],
            sku_name=r["SKU_NAME"],
            category=r["CATEGORY"],
            quantity=int(r["total_quantity"]),
            revenue=float(r["total_revenue"]),
        )
        for r in qty_rows
    ]

    top_rev = [
        SKUMetric(
            sku_id=r["SKU_ID"],
            sku_name=r["SKU_NAME"],
            category=r["CATEGORY"],
            quantity=int(r["total_quantity"]),
            revenue=float(r["total_revenue"]),
        )
        for r in rev_rows
    ]

    return SKUAnalysisResult(top_by_quantity=top_qty, top_by_revenue=top_rev)
