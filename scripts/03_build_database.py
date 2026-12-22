from pathlib import Path
import duckdb
import json
import math

DB = Path("database/supply_chain.duckdb")
DB.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(DB))

con.execute("SET memory_limit='1GB'")
con.execute("SET threads=2")
con.execute("SET temp_directory='database/temp'")

print("========== 1. BUILD STAR SCHEMA ==========")

con.execute(
    Path("sql/01_create_schema.sql").read_text()
)

print("PASS: Database schema created")

print("\n========== 2. TABLE VALIDATION ==========")

tables = [
    "dim_customer",
    "dim_product",
    "dim_date",
    "dim_geography",
    "fact_order_items",
    "v_supply_chain"
]

counts = {}

for table in tables:
    count = con.execute(
        f"SELECT COUNT(*) FROM analytics.{table}"
    ).fetchone()[0]

    counts[table] = count
    assert count > 0

    print(f"{table:<25} {count:>12,}")

raw_count = con.execute("""
    SELECT COUNT(*)
    FROM staging.supply_chain
""").fetchone()[0]

assert counts["fact_order_items"] == raw_count
assert counts["v_supply_chain"] == raw_count

print("PASS: No records lost during joins")

print("\n========== 3. KEY VALIDATION ==========")

keys = {
    "dim_customer": "customer_key",
    "dim_product": "product_key",
    "dim_date": "date_id",
    "dim_geography": "geography_id",
    "fact_order_items": "order_item_id"
}

for table, key in keys.items():
    total, unique = con.execute(f"""
        SELECT COUNT(*), COUNT(DISTINCT {key})
        FROM analytics.{table}
    """).fetchone()

    assert total == unique, table
    print(f"PASS: {table}.{key}")

print("\n========== 4. FOREIGN KEY VALIDATION ==========")

relationships = [
    ("dim_customer", "customer_key"),
    ("dim_product", "product_key"),
    ("dim_geography", "geography_id"),
    ("dim_date", "date_id")
]

for table, key in relationships:
    missing = con.execute(f"""
        SELECT COUNT(*)
        FROM analytics.fact_order_items f
        LEFT JOIN analytics.{table} d
        ON f.{key} = d.{key}
        WHERE d.{key} IS NULL
    """).fetchone()[0]

    assert missing == 0
    print(f"PASS: {key} — no orphan records")

print("\n========== 5. FINANCIAL RECONCILIATION ==========")

source = con.execute("""
    SELECT
        SUM(sales),
        SUM(net_sales),
        SUM(profit),
        SUM(order_item_quantity)
    FROM staging.supply_chain
""").fetchone()

target = con.execute("""
    SELECT
        SUM(gross_sales),
        SUM(net_sales),
        SUM(profit),
        SUM(quantity)
    FROM analytics.fact_order_items
""").fetchone()

for name, a, b in zip(
    ["Gross Sales", "Net Sales", "Profit", "Quantity"],
    source,
    target
):
    assert math.isclose(a, b, abs_tol=0.01, rel_tol=0)
    print(f"PASS: {name:<15} {b:>18,.2f}")

print("\n========== 6. BUSINESS SUMMARY ==========")

summary = con.execute("""
    SELECT
        COUNT(*) AS item_records,
        COUNT(DISTINCT order_id) AS orders,
        COUNT(DISTINCT customer_id) AS customers,
        COUNT(DISTINCT product_id) AS products,
        COUNT(DISTINCT market) AS markets,
        COUNT(DISTINCT order_country) AS countries,
        COUNT(DISTINCT category_name) AS categories,
        ROUND(SUM(gross_sales), 2) AS gross_sales,
        ROUND(SUM(net_sales), 2) AS net_sales,
        ROUND(SUM(profit), 2) AS recorded_profit,
        ROUND(AVG(is_late) * 100, 2) AS late_rate_all_pct,
        ROUND(
            AVG(is_late) FILTER (WHERE is_canceled = 0)
            * 100, 2
        ) AS late_rate_non_canceled_pct
    FROM analytics.v_supply_chain
""").fetchdf()

print(summary.T.to_string(header=False))

report = {
    "table_counts": counts,
    "source_records": raw_count,
    "validation": "passed",
    "financial_reconciliation": "passed"
}

Path("reports/python_eda/database_validation.json").write_text(
    json.dumps(report, indent=2)
)

con.execute("CHECKPOINT")
con.close()

print(f"\nDatabase: {DB}")
print(f"Database size: {DB.stat().st_size/1024**2:.2f} MB")

print("PASS: Star schema verified")
print("PASS: Financial totals reconciled")
print("========== STEP 04 COMPLETE ==========")
