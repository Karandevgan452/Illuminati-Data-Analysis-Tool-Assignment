"""Centralized metric definitions, SQL constants, and metric calculation helpers."""

# Source of truth metric definitions from Glossary & PLAN.md

REVENUE_METRIC = "NET_REVENUE"
REVENUE_DESCRIPTION = "Final billed revenue value including tax."

ORDERS_METRIC = "COUNT(DISTINCT ORDER_ID)"
ORDERS_DESCRIPTION = "Total count of unique order IDs."

AOV_FORMULA = "SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID)"
AOV_DESCRIPTION = "Average Order Value: total net revenue divided by total distinct orders."

SKU_QTY_METRIC = "SUM(QUANTITY)"
SKU_REVENUE_METRIC = "SUM(LINE_NET_VALUE)"


# Standardized SQL metric fragments
SQL_OVERALL_METRICS = """
    SELECT
        ROUND(CAST(SUM(NET_REVENUE) AS NUMERIC), 2) AS total_revenue,
        COUNT(DISTINCT ORDER_ID) AS total_orders,
        ROUND(CAST(SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID) AS NUMERIC), 7) AS avg_order_value
    FROM Orders
"""

SQL_OVERALL_METRICS_FILTERED = """
    SELECT
        ROUND(CAST(SUM(NET_REVENUE) AS NUMERIC), 2) AS total_revenue,
        COUNT(DISTINCT ORDER_ID) AS total_orders,
        ROUND(CAST(SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID) AS NUMERIC), 7) AS avg_order_value
    FROM Orders
    WHERE ORDER_DATETIME >= ? AND ORDER_DATETIME <= ?
"""
