"""Root cause and store decline analytical tools for Q8 analysis."""

from pydantic import BaseModel, Field
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service
from app.analytics.period_resolver import resolve_last_3_calendar_months


class DecliningStoreSummary(BaseModel):
    """Summary entry for a store with strictly monotonic monthly revenue decline."""
    store_id: str
    store_name: str
    city: str
    may_revenue: float
    june_revenue: float
    july_revenue: float
    pct_change: float


class ConsistentlyDecliningStoresResult(BaseModel):
    """Result object containing stores satisfying May > June > July decline."""
    period_start: str
    period_end: str
    total_declining_stores: int
    declining_stores: list[DecliningStoreSummary] = Field(default_factory=list)


class ChannelTrendEntry(BaseModel):
    """Channel performance change between May and July."""
    channel: str
    may_revenue: float
    july_revenue: float
    pct_change: float
    may_orders: int
    july_orders: int


class SKUDropEntry(BaseModel):
    """SKU experiencing noticeable volume/revenue drop."""
    sku_id: str
    sku_name: str
    category: str
    may_qty: int
    july_qty: int
    qty_diff: int
    may_revenue: float
    july_revenue: float
    revenue_diff: float


class PromoTrendEntry(BaseModel):
    """Monthly promo vs non-promo breakdown."""
    month: str
    orders_with_promo: int
    orders_without_promo: int
    discount_amount: float


class StoreDriverAnalysisResult(BaseModel):
    """Multi-dimensional root-cause breakdown for a declining store."""
    store_id: str
    store_name: str
    city: str
    may_revenue: float
    june_revenue: float
    july_revenue: float
    revenue_pct_change: float
    may_orders: int
    july_orders: int
    orders_pct_change: float
    may_aov: float
    july_aov: float
    aov_pct_change: float
    channel_trends: list[ChannelTrendEntry] = Field(default_factory=list)
    top_declining_skus: list[SKUDropEntry] = Field(default_factory=list)
    promo_trends: list[PromoTrendEntry] = Field(default_factory=list)
    primary_observed_driver: str


def find_consistently_declining_stores(db: DuckDBService | None = None) -> ConsistentlyDecliningStoresResult:
    """Finds all stores with strict monotonic revenue decline: May > June > July in last 3 months."""
    if db is None:
        db = get_duckdb_service()

    period = resolve_last_3_calendar_months(db)
    m_may, m_june, m_july = period.months[0], period.months[1], period.months[2]

    sql = """
        SELECT
            o.STORE_ID,
            s.STORE_NAME,
            s.CITY,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN o.NET_REVENUE ELSE 0 END) AS NUMERIC), 2) AS may_rev,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN o.NET_REVENUE ELSE 0 END) AS NUMERIC), 2) AS june_rev,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN o.NET_REVENUE ELSE 0 END) AS NUMERIC), 2) AS july_rev
        FROM Orders o
        JOIN Store_Master s ON o.STORE_ID = s.STORE_ID
        WHERE o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?
        GROUP BY o.STORE_ID, s.STORE_NAME, s.CITY
        HAVING may_rev > june_rev AND june_rev > july_rev
        ORDER BY ((july_rev - may_rev) / may_rev) ASC
    """
    rows = db.query_dicts(
        sql,
        [m_may, m_june, m_july, f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"]
    )

    declining_stores = []
    for r in rows:
        m_rev = float(r["may_rev"])
        j_rev = float(r["july_rev"])
        pct = round(((j_rev - m_rev) / m_rev * 100.0), 4) if m_rev > 0 else 0.0

        declining_stores.append(
            DecliningStoreSummary(
                store_id=r["STORE_ID"],
                store_name=r["STORE_NAME"],
                city=r["CITY"],
                may_revenue=m_rev,
                june_revenue=float(r["june_rev"]),
                july_revenue=j_rev,
                pct_change=pct,
            )
        )

    return ConsistentlyDecliningStoresResult(
        period_start=m_may,
        period_end=m_july,
        total_declining_stores=len(declining_stores),
        declining_stores=declining_stores,
    )


def analyze_store_drivers(store_id: str, db: DuckDBService | None = None) -> StoreDriverAnalysisResult:
    """Performs evidence-based driver analysis across revenue, orders, AOV, channels, SKUs, and promos for a store."""
    if db is None:
        db = get_duckdb_service()

    period = resolve_last_3_calendar_months(db)
    m_may, m_june, m_july = period.months[0], period.months[1], period.months[2]

    # Store info & monthly revenue/orders/aov
    sql_store = """
        SELECT
            o.STORE_ID,
            s.STORE_NAME,
            s.CITY,
            STRFTIME(o.ORDER_DATETIME, '%Y-%m') AS month_str,
            ROUND(CAST(SUM(o.NET_REVENUE) AS NUMERIC), 2) AS revenue,
            COUNT(DISTINCT o.ORDER_ID) AS orders,
            ROUND(CAST(SUM(o.NET_REVENUE) / COUNT(DISTINCT o.ORDER_ID) AS NUMERIC), 4) AS aov
        FROM Orders o
        JOIN Store_Master s ON o.STORE_ID = s.STORE_ID
        WHERE o.STORE_ID = ? AND o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?
        GROUP BY o.STORE_ID, s.STORE_NAME, s.CITY, month_str
        ORDER BY month_str ASC
    """
    store_rows = db.query_dicts(
        sql_store,
        [store_id, f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"]
    )

    if not store_rows:
        raise ValueError(f"No store data found for store_id '{store_id}'")

    store_name = store_rows[0]["STORE_NAME"]
    city = store_rows[0]["CITY"]

    m_data = {r["month_str"]: r for r in store_rows}

    may_rev = float(m_data.get(m_may, {}).get("revenue", 0.0))
    june_rev = float(m_data.get(m_june, {}).get("revenue", 0.0))
    july_rev = float(m_data.get(m_july, {}).get("revenue", 0.0))
    rev_pct = round(((july_rev - may_rev) / may_rev * 100.0), 2) if may_rev > 0 else 0.0

    may_ords = int(m_data.get(m_may, {}).get("orders", 0))
    july_ords = int(m_data.get(m_july, {}).get("orders", 0))
    ords_pct = round(((july_ords - may_ords) / may_ords * 100.0), 2) if may_ords > 0 else 0.0

    may_aov = float(m_data.get(m_may, {}).get("aov", 0.0))
    july_aov = float(m_data.get(m_july, {}).get("aov", 0.0))
    aov_pct = round(((july_aov - may_aov) / may_aov * 100.0), 2) if may_aov > 0 else 0.0

    # Channel trends
    sql_channel = """
        SELECT
            CHANNEL,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(ORDER_DATETIME, '%Y-%m') = ? THEN NET_REVENUE ELSE 0 END) AS NUMERIC), 2) AS may_rev,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(ORDER_DATETIME, '%Y-%m') = ? THEN NET_REVENUE ELSE 0 END) AS NUMERIC), 2) AS july_rev,
            COUNT(DISTINCT CASE WHEN STRFTIME(ORDER_DATETIME, '%Y-%m') = ? THEN ORDER_ID END) AS may_orders,
            COUNT(DISTINCT CASE WHEN STRFTIME(ORDER_DATETIME, '%Y-%m') = ? THEN ORDER_ID END) AS july_orders
        FROM Orders
        WHERE STORE_ID = ? AND ORDER_DATETIME >= ? AND ORDER_DATETIME <= ?
        GROUP BY CHANNEL
        ORDER BY may_rev DESC
    """
    ch_rows = db.query_dicts(
        sql_channel,
        [m_may, m_july, m_may, m_july, store_id, f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"]
    )

    channel_trends = []
    for cr in ch_rows:
        c_may_r = float(cr["may_rev"])
        c_jul_r = float(cr["july_rev"])
        c_pct = round(((c_jul_r - c_may_r) / c_may_r * 100.0), 2) if c_may_r > 0 else 0.0
        channel_trends.append(
            ChannelTrendEntry(
                channel=cr["CHANNEL"],
                may_revenue=c_may_r,
                july_revenue=c_jul_r,
                pct_change=c_pct,
                may_orders=int(cr["may_orders"]),
                july_orders=int(cr["july_orders"]),
            )
        )

    # SKU drops
    sql_sku = """
        SELECT
            d.SKU_ID,
            p.SKU_NAME,
            p.CATEGORY,
            SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN d.QUANTITY ELSE 0 END) AS may_qty,
            SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN d.QUANTITY ELSE 0 END) AS july_qty,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN d.LINE_NET_VALUE ELSE 0 END) AS NUMERIC), 2) AS may_rev,
            ROUND(CAST(SUM(CASE WHEN STRFTIME(o.ORDER_DATETIME, '%Y-%m') = ? THEN d.LINE_NET_VALUE ELSE 0 END) AS NUMERIC), 2) AS july_rev
        FROM Order_Details d
        JOIN Product_Master p ON d.SKU_ID = p.SKU_ID
        JOIN Orders o ON d.ORDER_ID = o.ORDER_ID
        WHERE o.STORE_ID = ? AND o.ORDER_DATETIME >= ? AND o.ORDER_DATETIME <= ?
        GROUP BY d.SKU_ID, p.SKU_NAME, p.CATEGORY
        HAVING may_qty > july_qty
        ORDER BY (may_rev - july_rev) DESC
        LIMIT 5
    """
    sku_rows = db.query_dicts(
        sql_sku,
        [m_may, m_july, m_may, m_july, store_id, f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"]
    )

    top_declining_skus = [
        SKUDropEntry(
            sku_id=sr["SKU_ID"],
            sku_name=sr["SKU_NAME"],
            category=sr["CATEGORY"],
            may_qty=int(sr["may_qty"]),
            july_qty=int(sr["july_qty"]),
            qty_diff=int(sr["may_qty"]) - int(sr["july_qty"]),
            may_revenue=float(sr["may_rev"]),
            july_revenue=float(sr["july_rev"]),
            revenue_diff=round(float(sr["may_rev"]) - float(sr["july_rev"]), 2),
        )
        for sr in sku_rows
    ]

    # Promo trends
    sql_promo = """
        SELECT
            STRFTIME(ORDER_DATETIME, '%Y-%m') AS month_str,
            COUNT(DISTINCT CASE WHEN PROMO_ID IS NOT NULL AND PROMO_ID != '' THEN ORDER_ID END) AS orders_with_promo,
            COUNT(DISTINCT CASE WHEN PROMO_ID IS NULL OR PROMO_ID = '' THEN ORDER_ID END) AS orders_without_promo,
            ROUND(CAST(SUM(DISCOUNT_AMOUNT) AS NUMERIC), 2) AS discount_amount
        FROM Orders
        WHERE STORE_ID = ? AND ORDER_DATETIME >= ? AND ORDER_DATETIME <= ?
        GROUP BY month_str
        ORDER BY month_str ASC
    """
    promo_rows = db.query_dicts(
        sql_promo,
        [store_id, f"{period.start_date} 00:00:00", f"{period.end_date} 23:59:59"]
    )
    promo_trends = [
        PromoTrendEntry(
            month=pr["month_str"],
            orders_with_promo=int(pr["orders_with_promo"]),
            orders_without_promo=int(pr["orders_without_promo"]),
            discount_amount=float(pr["discount_amount"]),
        )
        for pr in promo_rows
    ]

    # Primary driver logic summary
    if abs(ords_pct) > abs(aov_pct):
        # Channel with largest revenue drop
        worst_channel = min(channel_trends, key=lambda c: c.pct_change) if channel_trends else None
        worst_ch_name = worst_channel.channel if worst_channel else "all channels"
        driver_desc = (
            f"Revenue drop (-{abs(rev_pct):.1f}%) appears primarily driven by falling order volume (-{abs(ords_pct):.1f}%), "
            f"with {worst_ch_name} showing the largest channel drop ({worst_channel.pct_change:+.1f}%). "
            f"AOV experienced a secondary change of {aov_pct:+.1f}%."
        )
    else:
        driver_desc = (
            f"Revenue drop (-{abs(rev_pct):.1f}%) appears primarily driven by lower Average Order Value ({aov_pct:+.1f}%), "
            f"while order volume changed by {ords_pct:+.1f}%."
        )

    return StoreDriverAnalysisResult(
        store_id=store_id,
        store_name=store_name,
        city=city,
        may_revenue=may_rev,
        june_revenue=june_rev,
        july_revenue=july_rev,
        revenue_pct_change=rev_pct,
        may_orders=may_ords,
        july_orders=july_ords,
        orders_pct_change=ords_pct,
        may_aov=may_aov,
        july_aov=july_aov,
        aov_pct_change=aov_pct,
        channel_trends=channel_trends,
        top_declining_skus=top_declining_skus,
        promo_trends=promo_trends,
        primary_observed_driver=driver_desc,
    )
