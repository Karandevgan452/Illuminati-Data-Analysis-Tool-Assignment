"""Data catalog defining sheet specifications, column schemas, and relationship constraints."""

from typing import Any

REQUIRED_SHEETS: list[str] = [
    "README",
    "Store_Master",
    "Product_Master",
    "Customer_Master",
    "Promotions",
    "Calendar",
    "Orders",
    "Order_Details",
    "Glossary",
]

EXPECTED_COLUMNS: dict[str, list[str]] = {
    "Store_Master": [
        "STORE_ID",
        "STORE_NAME",
        "CITY",
        "STATE",
        "REGION",
        "STORE_FORMAT",
        "OPENING_DATE",
        "CITY_PRICE_INDEX",
        "PERFORMANCE_FACTOR",
        "STATUS",
    ],
    "Product_Master": [
        "SKU_ID",
        "SKU_NAME",
        "CATEGORY",
        "VEG_NONVEG",
        "BASE_PRICE_INR",
        "EST_COGS_PCT",
        "STATUS",
    ],
    "Customer_Master": [
        "CUSTOMER_ID",
        "HOME_CITY",
        "CUSTOMER_SEGMENT",
        "JOIN_DATE",
    ],
    "Promotions": [
        "PROMO_ID",
        "PROMO_NAME",
        "PROMO_TYPE",
        "START_DATE",
        "END_DATE",
        "APPLICABLE_DAYS",
        "APPLICABILITY",
        "DISCOUNT_PCT",
        "MIN_BILL_VALUE",
        "MAX_DISCOUNT_INR",
    ],
    "Calendar": [
        "DATE",
        "YEAR",
        "MONTH",
        "MONTH_NO",
        "DAY_NAME",
        "DAY_TYPE",
        "FESTIVE_PERIOD",
    ],
    "Orders": [
        "ORDER_ID",
        "ORDER_DATETIME",
        "STORE_ID",
        "CUSTOMER_ID",
        "CHANNEL",
        "TOTAL_QTY",
        "GROSS_BILL_VALUE",
        "DISCOUNT_AMOUNT",
        "PROMO_ID",
        "NET_BEFORE_TAX",
        "TAX_AMOUNT",
        "NET_REVENUE",
    ],
    "Order_Details": [
        "ORDER_DETAIL_ID",
        "ORDER_ID",
        "SKU_ID",
        "QUANTITY",
        "UNIT_PRICE",
        "LINE_GROSS_VALUE",
        "LINE_DISCOUNT",
        "LINE_NET_VALUE",
        "EST_COGS",
    ],
}

PRIMARY_KEYS: dict[str, str] = {
    "Store_Master": "STORE_ID",
    "Product_Master": "SKU_ID",
    "Customer_Master": "CUSTOMER_ID",
    "Promotions": "PROMO_ID",
    "Calendar": "DATE",
    "Orders": "ORDER_ID",
    "Order_Details": "ORDER_DETAIL_ID",
}

# (Child sheet, Foreign Key Column) -> (Parent sheet, Primary Key Column, allow_null)
FOREIGN_KEYS: list[tuple[str, str, str, str, bool]] = [
    ("Orders", "STORE_ID", "Store_Master", "STORE_ID", False),
    ("Orders", "CUSTOMER_ID", "Customer_Master", "CUSTOMER_ID", True),
    ("Orders", "PROMO_ID", "Promotions", "PROMO_ID", True),
    ("Order_Details", "ORDER_ID", "Orders", "ORDER_ID", False),
    ("Order_Details", "SKU_ID", "Product_Master", "SKU_ID", False),
]

NON_NEGATIVE_COLUMNS: list[tuple[str, str]] = [
    ("Orders", "GROSS_BILL_VALUE"),
    ("Orders", "DISCOUNT_AMOUNT"),
    ("Orders", "NET_BEFORE_TAX"),
    ("Orders", "TAX_AMOUNT"),
    ("Orders", "NET_REVENUE"),
    ("Order_Details", "QUANTITY"),
    ("Order_Details", "UNIT_PRICE"),
    ("Order_Details", "LINE_GROSS_VALUE"),
    ("Order_Details", "LINE_NET_VALUE"),
]
