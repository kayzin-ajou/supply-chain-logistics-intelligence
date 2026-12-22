from pathlib import Path
import pandas as pd
import numpy as np
import json
import re

RAW = Path("data/raw/DataCoSupplyChainDataset.csv")
OUT = Path("data/processed/supply_chain_clean.parquet")
REPORT = Path("reports/python_eda")

OUT.parent.mkdir(parents=True, exist_ok=True)
REPORT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW, encoding="latin1", low_memory=False)
raw_rows = len(df)
raw_columns = len(df.columns)

print("========== 1. RAW DATA ==========")
print(f"Rows: {raw_rows:,}")
print(f"Columns: {raw_columns}")

print("\n========== 2. STANDARDIZE COLUMNS ==========")

df.columns = [
    re.sub(r"[^a-z0-9]+", "_", c.lower()).strip("_")
    for c in df.columns
]

df = df.rename(columns={
    "order_date_dateorders": "order_date",
    "shipping_date_dateorders": "shipping_date",
    "days_for_shipping_real": "actual_shipping_days",
    "days_for_shipment_scheduled": "scheduled_shipping_days",
    "late_delivery_risk": "is_late",
    "benefit_per_order": "benefit",
    "order_profit_per_order": "profit",
    "type": "payment_type"
})

assert df.columns.is_unique

print("\n========== 3. REMOVE SENSITIVE DATA ==========")

remove_columns = [
    "customer_email",
    "customer_fname",
    "customer_lname",
    "customer_password",
    "customer_street",
    "customer_zipcode",
    "customer_city",
    "customer_state",
    "latitude",
    "longitude",
    "order_zipcode",
    "product_description",
    "product_image"
]

removed = [c for c in remove_columns if c in df.columns]
df = df.drop(columns=removed)

print(f"Removed columns: {len(removed)}")

print("\n========== 4. DATA QUALITY ==========")

duplicates = int(df.duplicated().sum())
duplicate_item_ids = int(df["order_item_id"].duplicated().sum())

print(f"Duplicate rows after column removal: {duplicates}")
print(f"Duplicate item IDs: {duplicate_item_ids}")

assert duplicate_item_ids == 0, "Duplicate order item IDs"

for col in ["order_date", "shipping_date"]:
    df[col] = pd.to_datetime(
        df[col],
        format="%m/%d/%Y %H:%M",
        errors="coerce"
    )

required = [
    "order_id",
    "order_item_id",
    "customer_id",
    "product_card_id",
    "order_date",
    "shipping_date",
    "sales",
    "profit",
    "is_late",
    "delivery_status",
    "actual_shipping_days",
    "scheduled_shipping_days"
]

assert df[required].notna().all().all(), "Missing critical values"

for col in df.select_dtypes(include=["object", "string"]).columns:
    df[col] = df[col].str.strip()

assert df["is_late"].isin([0, 1]).all()
assert df["sales"].ge(0).all()
assert df["order_item_quantity"].gt(0).all()
assert df["actual_shipping_days"].ge(0).all()
assert df["scheduled_shipping_days"].ge(0).all()

print("PASS: Critical fields validated")

print("\n========== 5. FEATURE ENGINEERING ==========")

df["order_year"] = df["order_date"].dt.year
df["order_month"] = df["order_date"].dt.month
df["order_quarter"] = df["order_date"].dt.quarter
df["order_weekday"] = df["order_date"].dt.day_name()
df["order_hour"] = df["order_date"].dt.hour
df["year_month"] = df["order_date"].dt.strftime("%Y-%m")

df["shipping_delay_days"] = (
    df["actual_shipping_days"] -
    df["scheduled_shipping_days"]
)

df["is_canceled"] = (
    df["delivery_status"].str.lower() == "shipping canceled"
).astype("int8")

df["is_loss"] = (df["profit"] < 0).astype("int8")

df["net_sales"] = df["order_item_total"]

df["profit_margin_pct"] = np.where(
    df["net_sales"] > 0,
    df["profit"] / df["net_sales"] * 100,
    np.nan
)

df["discount_pct"] = df["order_item_discount_rate"] * 100

df["delivery_performance"] = np.select(
    [
        df["is_canceled"].eq(1),
        df["delivery_status"].eq("Late delivery"),
        df["delivery_status"].eq("Advance shipping"),
        df["delivery_status"].eq("Shipping on time")
    ],
    [
        "Canceled",
        "Late",
        "Early",
        "On Time"
    ],
    default="Unknown"
)

assert not df["delivery_performance"].eq("Unknown").any()

print("\n========== 6. BUSINESS CONSISTENCY ==========")

late_mismatch = int(
    (
        df["is_late"] !=
        df["delivery_status"].eq("Late delivery").astype(int)
    ).sum()
)

print(f"Late label mismatches: {late_mismatch}")

print(
    "Benefit and profit match:",
    bool(np.allclose(df["benefit"], df["profit"]))
)

print(
    "Sales reconciliation mismatches:",
    int(
        (~np.isclose(
            df["sales"] - df["order_item_discount"],
            df["net_sales"],
            atol=0.02
        )).sum()
    )
)

print("\n========== 7. SAVE CLEAN DATA ==========")

df.to_parquet(OUT, index=False, compression="zstd")

check = pd.read_parquet(OUT)

assert len(check) == raw_rows
assert check["order_item_id"].is_unique
assert not set(removed).intersection(check.columns)

eligible = df[df["is_canceled"].eq(0)]

quality = {
    "raw_records": raw_rows,
    "clean_records": len(df),
    "raw_columns": raw_columns,
    "clean_columns": len(df.columns),
    "retention_pct": round(len(df) / raw_rows * 100, 4),
    "duplicate_item_ids": duplicate_item_ids,
    "removed_columns": removed,
    "missing_values": {
        k: int(v)
        for k, v in df.isna().sum().items()
        if v > 0
    },
    "unique_orders": int(df["order_id"].nunique()),
    "unique_customers": int(df["customer_id"].nunique()),
    "unique_products": int(df["product_card_id"].nunique()),
    "gross_sales_all_records": round(float(df["sales"].sum()), 2),
    "net_sales_all_records": round(float(df["net_sales"].sum()), 2),
    "recorded_profit_all_records": round(float(df["profit"].sum()), 2),
    "late_rate_all_items_pct": round(float(df["is_late"].mean()*100), 4),
    "late_rate_non_canceled_items_pct": round(
        float(eligible["is_late"].mean()*100), 4
    ),
    "canceled_records": int(df["is_canceled"].sum()),
    "late_label_mismatches": late_mismatch,
    "start_date": str(df["order_date"].min()),
    "end_date": str(df["order_date"].max())
}

(REPORT / "data_quality_report.json").write_text(
    json.dumps(quality, indent=2)
)

dictionary = pd.DataFrame({
    "column": df.columns,
    "data_type": df.dtypes.astype(str).values,
    "missing_count": df.isna().sum().values,
    "unique_values": df.nunique().values
})

dictionary.to_csv(
    REPORT / "data_dictionary.csv",
    index=False
)

print("\n========== 8. FINAL RESULTS ==========")

print(json.dumps(quality, indent=2))

print(f"\nParquet size: {OUT.stat().st_size/1024**2:.2f} MB")
print("PASS: Sensitive columns removed")
print("PASS: Parquet verified")
print("PASS: Data quality report generated")
print("PASS: Data dictionary generated")
print("========== STEP 03 COMPLETE ==========")
