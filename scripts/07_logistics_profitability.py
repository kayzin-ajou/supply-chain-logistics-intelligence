from pathlib import Path
import duckdb
import pandas as pd
import numpy as np
import json

DB = Path("database/supply_chain.duckdb")
OUT = Path("dashboard/data")
REPORT = Path("reports/python_eda")

con = duckdb.connect(str(DB))

con.execute("SET memory_limit='1GB'")
con.execute("SET threads=2")

SOURCE = "analytics.v_supply_chain"

LOGISTICS = """
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days,
    SUM(
        CASE WHEN is_canceled = 0
        THEN GREATEST(shipping_delay_days, 0)
        ELSE 0 END
    ) AS total_positive_delay_days,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(
        SUM(net_sales) FILTER (
            WHERE is_canceled = 0 AND is_late = 1
        ), 2
    ) AS late_associated_sales
"""

FINANCE = """
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    SUM(is_loss) AS loss_items,
    ROUND(100.0 * AVG(is_loss), 2) AS loss_rate_pct,
    ROUND(
        SUM(CASE WHEN profit < 0 THEN -profit ELSE 0 END),
        2
    ) AS recorded_loss_amount,
    ROUND(
        SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END),
        2
    ) AS positive_profit_amount
"""

queries = {}

print("========== STEP 08: LOGISTICS INTELLIGENCE ==========")

logistics_groups = {
    "logistics_market_shipping": [
        "market", "shipping_mode"
    ],
    "logistics_region_shipping": [
        "market", "order_region", "shipping_mode"
    ],
    "logistics_country": [
        "order_country"
    ],
    "logistics_category": [
        "category_name"
    ],
    "logistics_monthly_shipping": [
        "year_month", "shipping_mode"
    ],
    "logistics_weekday": [
        "weekday"
    ],
    "logistics_hourly": [
        "order_hour"
    ],
    "logistics_segment": [
        "customer_segment"
    ]
}

for name, columns in logistics_groups.items():
    group = ", ".join(columns)

    queries[name] = f"""
        SELECT
            {group},
            {LOGISTICS}
        FROM {SOURCE}
        GROUP BY {group}
        ORDER BY late_items DESC
    """

queries["logistics_delay_distribution"] = f"""
    SELECT
        shipping_mode,
        shipping_delay_days,
        COUNT(*) AS item_records,
        COUNT(DISTINCT order_id) AS orders
    FROM {SOURCE}
    WHERE is_canceled = 0
    GROUP BY shipping_mode, shipping_delay_days
    ORDER BY shipping_mode, shipping_delay_days
"""

queries["logistics_priority"] = f"""
    WITH base AS (
        SELECT
            shipping_mode,
            {LOGISTICS}
        FROM {SOURCE}
        GROUP BY shipping_mode
    )
    SELECT
        *,
        ROUND(
            100.0 * late_items /
            NULLIF(SUM(late_items) OVER (), 0), 2
        ) AS late_volume_share_pct,
        ROUND(
            100.0 * total_positive_delay_days /
            NULLIF(
                SUM(total_positive_delay_days) OVER (), 0
            ), 2
        ) AS delay_burden_share_pct,
        DENSE_RANK() OVER (
            ORDER BY late_items DESC
        ) AS volume_priority_rank,
        DENSE_RANK() OVER (
            ORDER BY total_positive_delay_days DESC
        ) AS delay_priority_rank
    FROM base
    ORDER BY volume_priority_rank
"""

print("========== STEP 09: PROFITABILITY INTELLIGENCE ==========")

finance_groups = {
    "profit_market": ["market"],
    "profit_category": ["category_name"],
    "profit_product": [
        "product_id", "product_name", "category_name"
    ],
    "profit_segment": ["customer_segment"],
    "profit_shipping": ["shipping_mode"],
    "profit_delivery_status": ["delivery_performance"],
    "profit_monthly": ["year_month"],
    "profit_order_status": ["order_status"]
}

for name, columns in finance_groups.items():
    group = ", ".join(columns)

    queries[name] = f"""
        SELECT
            {group},
            {FINANCE}
        FROM {SOURCE}
        GROUP BY {group}
        ORDER BY net_sales DESC
    """

queries["profit_discount_band"] = f"""
    WITH base AS (
        SELECT *,
            CASE
                WHEN discount_pct < 5 THEN '0–<5%'
                WHEN discount_pct < 10 THEN '5–<10%'
                WHEN discount_pct < 15 THEN '10–<15%'
                WHEN discount_pct < 20 THEN '15–<20%'
                ELSE '20%+'
            END AS discount_band,
            FLOOR(LEAST(discount_pct, 20)/5)
                AS band_order
        FROM {SOURCE}
    )
    SELECT
        discount_band,
        band_order,
        {FINANCE}
    FROM base
    GROUP BY discount_band, band_order
    ORDER BY band_order
"""

queries["profit_product_pareto"] = f"""
    WITH products AS (
        SELECT
            product_id,
            ANY_VALUE(product_name) AS product_name,
            SUM(net_sales) AS net_sales,
            SUM(profit) AS recorded_profit
        FROM {SOURCE}
        GROUP BY product_id
    ),
    ranked AS (
        SELECT
            *,
            ROW_NUMBER() OVER (
                ORDER BY net_sales DESC, product_id
            ) AS sales_rank,
            100.0 * net_sales /
                NULLIF(SUM(net_sales) OVER (), 0)
                AS sales_share_pct,
            100.0 * SUM(net_sales) OVER (
                ORDER BY net_sales DESC, product_id
                ROWS BETWEEN UNBOUNDED PRECEDING
                AND CURRENT ROW
            ) / NULLIF(
                SUM(net_sales) OVER (), 0
            ) AS cumulative_sales_pct
        FROM products
    )
    SELECT
        *,
        CASE
            WHEN cumulative_sales_pct-sales_share_pct < 80
                THEN 'A'
            WHEN cumulative_sales_pct-sales_share_pct < 95
                THEN 'B'
            ELSE 'C'
        END AS abc_class
    FROM ranked
    ORDER BY sales_rank
"""

queries["profit_loss_drivers"] = f"""
    SELECT
        category_name,
        COUNT(*) AS loss_items,
        ROUND(SUM(-profit), 2) AS recorded_loss_amount,
        ROUND(SUM(net_sales), 2) AS associated_net_sales
    FROM {SOURCE}
    WHERE profit < 0
    GROUP BY category_name
    ORDER BY recorded_loss_amount DESC
"""

print("\n========== BUILD ANALYTICS TABLES ==========")

sql_statements = []

for name, query in queries.items():

    sql = f"""
    CREATE OR REPLACE TABLE analytics.{name} AS
    {query.strip()};
    """

    con.execute(sql)
    sql_statements.append(sql)

    df = con.execute(
        f"SELECT * FROM analytics.{name}"
    ).fetchdf()

    assert len(df) > 0

    path = OUT / f"{name}.csv"
    df.to_csv(path, index=False)

    assert len(pd.read_csv(path)) == len(df)

    print(f"PASS: {name:<32} {len(df):>6,}")

Path("sql/03_logistics_profitability.sql").write_text(
    "\n\n".join(sql_statements)
)

print("\n========== RECONCILIATION ==========")

for name in logistics_groups:

    total = con.execute(f"""
        SELECT
            SUM(item_records),
            SUM(late_items),
            SUM(canceled_items)
        FROM analytics.{name}
    """).fetchone()

    assert total == (180519, 98977, 7754), name

    print(f"PASS: {name}")

for name in [
    *finance_groups,
    "profit_discount_band"
]:

    total = con.execute(f"""
        SELECT
            SUM(item_records),
            SUM(net_sales),
            SUM(recorded_profit),
            SUM(loss_items)
        FROM analytics.{name}
    """).fetchone()

    count = con.execute(
        f"SELECT COUNT(*) FROM analytics.{name}"
    ).fetchone()[0]

    tolerance = 0.01*(count+1)

    assert total[0] == 180519
    assert abs(total[1]-33054402.38) <= tolerance
    assert abs(total[2]-3966902.97) <= tolerance
    assert total[3] == 33784

    print(f"PASS: {name}")

print("\n========== SHIPPING PRIORITY ==========")

priority = con.execute("""
    SELECT
        shipping_mode,
        late_items,
        late_rate_pct,
        late_volume_share_pct,
        total_positive_delay_days,
        delay_burden_share_pct,
        volume_priority_rank,
        delay_priority_rank
    FROM analytics.logistics_priority
""").fetchdf()

print(priority.to_string(index=False))

print("\n========== PROFITABILITY SUMMARY ==========")

profit = con.execute(f"""
    SELECT
        {FINANCE}
    FROM {SOURCE}
""").fetchdf()

print(profit.T.to_string(header=False))

print("\n========== PRODUCT ABC ANALYSIS ==========")

abc = con.execute("""
    SELECT
        abc_class,
        COUNT(*) AS products,
        ROUND(SUM(net_sales), 2) AS net_sales,
        ROUND(SUM(sales_share_pct), 2) AS sales_share_pct,
        ROUND(SUM(recorded_profit), 2) AS recorded_profit
    FROM analytics.profit_product_pareto
    GROUP BY abc_class
    ORDER BY abc_class
""").fetchdf()

assert abc["products"].sum() == 118
assert np.isclose(
    abc["sales_share_pct"].sum(),
    100, atol=0.03
)

abc.to_csv(
    OUT / "profit_abc_summary.csv",
    index=False
)

con.register("abc_result", abc)

con.execute("""
    CREATE OR REPLACE TABLE analytics.profit_abc_summary AS
    SELECT * FROM abc_result
""")

con.unregister("abc_result")

print(abc.to_string(index=False))

print("\n========== TOP LOSS CATEGORIES ==========")

loss = con.execute("""
    SELECT *
    FROM analytics.profit_loss_drivers
    LIMIT 10
""").fetchdf()

print(loss.to_string(index=False))

summary = {
    "logistics_tables": 10,
    "profitability_tables": 12,
    "total_new_tables": len(queries)+1,
    "source_item_records": 180519,
    "late_items": 98977,
    "loss_items": 33784,
    "recorded_loss_amount": float(
        profit.loc[0, "recorded_loss_amount"]
    ),
    "positive_profit_amount": float(
        profit.loc[0, "positive_profit_amount"]
    ),
    "top_late_volume_mode": str(
        priority.loc[
            priority["volume_priority_rank"].idxmin(),
            "shipping_mode"
        ]
    ),
    "top_delay_burden_mode": str(
        priority.loc[
            priority["delay_priority_rank"].idxmin(),
            "shipping_mode"
        ]
    ),
    "reconciliation": "passed"
}

(REPORT / "logistics_profitability_summary.json").write_text(
    json.dumps(summary, indent=2)
)

con.execute("CHECKPOINT")
con.close()

print("\nPASS: Logistics intelligence completed")
print("PASS: Profitability intelligence completed")
print("PASS: ABC product classification completed")
print("PASS: Financial reconciliation completed")
print("========== STEPS 08 & 09 COMPLETE ==========")
