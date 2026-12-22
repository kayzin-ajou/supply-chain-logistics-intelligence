from pathlib import Path
import duckdb
import pandas as pd
import json
import math

DB = Path("database/supply_chain.duckdb")
OUT = Path("dashboard/data")
REPORT = Path("reports/python_eda")

OUT.mkdir(parents=True, exist_ok=True)
REPORT.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(DB))
con.execute("SET memory_limit='1GB'")
con.execute("SET threads=2")

SOURCE = "analytics.v_supply_chain"

METRICS = """
    COUNT(*) AS item_records,
    COUNT(DISTINCT order_id) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity) AS units,
    ROUND(SUM(gross_sales), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(net_sales), 2) AS net_sales,
    ROUND(SUM(profit), 2) AS recorded_profit,
    ROUND(
        100.0 * SUM(profit) /
        NULLIF(SUM(net_sales), 0), 2
    ) AS profit_margin_pct,
    ROUND(
        SUM(net_sales) /
        NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS avg_order_value,
    SUM(is_late) AS late_items,
    SUM(is_canceled) AS canceled_items,
    SUM(is_loss) AS loss_items,
    COUNT(*) FILTER (
        WHERE is_canceled = 0
    ) AS eligible_items,
    ROUND(
        100.0 * AVG(is_late), 2
    ) AS late_rate_all_pct,
    ROUND(
        100.0 * AVG(is_late)
        FILTER (WHERE is_canceled = 0), 2
    ) AS late_rate_pct,
    ROUND(
        100.0 * AVG(is_canceled), 2
    ) AS cancellation_rate_pct,
    ROUND(
        100.0 * AVG(is_loss), 2
    ) AS loss_rate_pct,
    ROUND(
        AVG(actual_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_actual_shipping_days,
    ROUND(
        AVG(scheduled_shipping_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_scheduled_shipping_days,
    ROUND(
        AVG(shipping_delay_days)
        FILTER (WHERE is_canceled = 0), 2
    ) AS avg_delay_days
"""

queries = {
    "kpi_summary": f"""
        SELECT
            {METRICS},
            COUNT(DISTINCT product_id) AS products,
            COUNT(DISTINCT market) AS markets,
            COUNT(DISTINCT order_country) AS countries,
            COUNT(DISTINCT category_name) AS categories,
            MIN(order_date) AS start_date,
            MAX(order_date) AS end_date
        FROM {SOURCE}
    """
}

dimensions = {
    "monthly_performance": ["year_month", "year", "month"],
    "yearly_performance": ["year"],
    "market_performance": ["market"],
    "country_performance": ["order_country"],
    "region_performance": ["market", "order_region"],
    "category_performance": ["category_name"],
    "product_performance": [
        "product_id", "product_name", "category_name"
    ],
    "department_performance": ["department_name"],
    "segment_performance": ["customer_segment"],
    "shipping_performance": ["shipping_mode"],
    "delivery_status_summary": ["delivery_performance"]
}

for table, columns in dimensions.items():
    group = ", ".join(columns)

    order = (
        group if table in [
            "monthly_performance",
            "yearly_performance"
        ] else "net_sales DESC"
    )

    queries[table] = f"""
        SELECT
            {group},
            {METRICS}
        FROM {SOURCE}
        GROUP BY {group}
        ORDER BY {order}
    """

print("========== 1. BUILD KPI TABLES ==========")

sql_statements = []

for table, query in queries.items():

    sql = f"""
    CREATE OR REPLACE TABLE analytics.{table} AS
    {query.strip()};
    """

    con.execute(sql)
    sql_statements.append(sql)

    count = con.execute(
        f"SELECT COUNT(*) FROM analytics.{table}"
    ).fetchone()[0]

    assert count > 0, table

    print(f"PASS: {table:<28} {count:>8,}")

Path("sql/02_business_kpi.sql").write_text(
    "\n\n".join(sql_statements)
)

print("\n========== 2. EXECUTIVE KPI ==========")

kpi = con.execute("""
    SELECT *
    FROM analytics.kpi_summary
""").fetchdf()

print(kpi.T.to_string(header=False))

assert int(kpi.loc[0, "item_records"]) == 180519
assert int(kpi.loc[0, "orders"]) == 65752
assert int(kpi.loc[0, "customers"]) == 20652
assert int(kpi.loc[0, "products"]) == 118
assert int(kpi.loc[0, "late_items"]) == 98977
assert int(kpi.loc[0, "canceled_items"]) == 7754

print("\nPASS: Executive KPI verified")

print("\n========== 3. RECONCILIATION ==========")

total = kpi.iloc[0]

for table in dimensions:

    result = con.execute(f"""
        SELECT
            SUM(item_records),
            SUM(net_sales),
            SUM(recorded_profit),
            SUM(late_items),
            SUM(canceled_items),
            SUM(units)
        FROM analytics.{table}
    """).fetchone()

    assert result[0] == total["item_records"], table

    assert math.isclose(
        float(result[1]),
        float(total["net_sales"]),
        abs_tol=0.01 * (
            con.execute(
                f"SELECT COUNT(*) FROM analytics.{table}"
            ).fetchone()[0] + 1
        ),
        rel_tol=0
    ), table

    assert math.isclose(
        float(result[2]),
        float(total["recorded_profit"]),
        abs_tol=0.01 * (
            con.execute(
                f"SELECT COUNT(*) FROM analytics.{table}"
            ).fetchone()[0] + 1
        ),
        rel_tol=0
    ), table

    assert result[3] == total["late_items"], table
    assert result[4] == total["canceled_items"], table
    assert result[5] == total["units"], table

    print(f"PASS: {table}")

print("\n========== 4. EXPORT DASHBOARD DATA ==========")

for table in queries:

    df = con.execute(
        f"SELECT * FROM analytics.{table}"
    ).fetchdf()

    path = OUT / f"{table}.csv"
    df.to_csv(path, index=False)

    check = pd.read_csv(path)
    assert len(check) == len(df)

    print(f"PASS: {path.name}")

print("\n========== 5. SHIPPING PERFORMANCE ==========")

print(con.execute("""
    SELECT
        shipping_mode,
        item_records,
        late_items,
        canceled_items,
        late_rate_pct,
        avg_actual_shipping_days,
        avg_delay_days
    FROM analytics.shipping_performance
    ORDER BY late_rate_pct DESC
""").fetchdf().to_string(index=False))

print("\n========== 6. MARKET PERFORMANCE ==========")

print(con.execute("""
    SELECT
        market,
        orders,
        net_sales,
        recorded_profit,
        profit_margin_pct,
        late_rate_pct
    FROM analytics.market_performance
    ORDER BY net_sales DESC
""").fetchdf().to_string(index=False))

print("\n========== 7. TOP 10 PRODUCTS ==========")

print(con.execute("""
    SELECT
        product_name,
        net_sales,
        recorded_profit,
        profit_margin_pct
    FROM analytics.product_performance
    ORDER BY net_sales DESC
    LIMIT 10
""").fetchdf().to_string(index=False))

print("\n========== 8. SAVE KPI REPORT ==========")

summary = json.loads(
    kpi.to_json(orient="records", date_format="iso")
)[0]

(REPORT / "business_kpi_summary.json").write_text(
    json.dumps(summary, indent=2)
)

validation = {
    "analytics_tables": len(queries),
    "csv_exports": len(queries),
    "source_records": int(total["item_records"]),
    "reconciliation": "passed",
    "validation": "passed"
}

(REPORT / "kpi_validation.json").write_text(
    json.dumps(validation, indent=2)
)

con.execute("CHECKPOINT")
con.close()

print("\nPASS: SQL analytics generated")
print("PASS: All KPI tables reconciled")
print("PASS: Dashboard datasets exported")
print("PASS: Business KPI report generated")
print("========== STEP 05 COMPLETE ==========")
