from pathlib import Path
import pandas as pd

path = Path("data/raw/DataCoSupplyChainDataset.csv")

assert path.exists(), f"Missing dataset: {path}"

df = pd.read_csv(path, encoding="latin1", low_memory=False)

print("========== DATASET OVERVIEW ==========")
print(f"Records: {len(df):,}")
print(f"Columns: {len(df.columns)}")
print(f"Duplicate rows: {df.duplicated().sum():,}")
print(f"Memory: {df.memory_usage(deep=True).sum()/1024**2:.2f} MB")

print("\n========== COLUMN VALIDATION ==========")

required = [
    "Order Id",
    "Order Item Id",
    "Customer Id",
    "Product Card Id",
    "Sales",
    "Benefit per order",
    "Late_delivery_risk",
    "Delivery Status",
    "Shipping Mode",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "order date (DateOrders)",
    "shipping date (DateOrders)"
]

missing = set(required) - set(df.columns)
assert not missing, f"Missing columns: {missing}"

for col in df.columns:
    print(f"{col}: {df[col].dtype}")

print("\n========== MISSING VALUES ==========")
print(df.isna().sum().sort_values(ascending=False).head(15))

print("\n========== BUSINESS OVERVIEW ==========")
print(f"Unique orders: {df['Order Id'].nunique():,}")
print(f"Unique customers: {df['Customer Id'].nunique():,}")
print(f"Unique products: {df['Product Card Id'].nunique():,}")
print(f"Late delivery rate: {df['Late_delivery_risk'].mean():.2%}")

print("\n========== DELIVERY STATUS ==========")
print(df["Delivery Status"].value_counts())

print("\n========== SHIPPING MODE ==========")
print(df["Shipping Mode"].value_counts())

print("\n========== DATE RANGE ==========")
dates = pd.to_datetime(
    df["order date (DateOrders)"],
    errors="coerce"
)
print("Start:", dates.min())
print("End:", dates.max())

print("\n========== VALIDATION ==========")
assert len(df) > 0
assert df["Late_delivery_risk"].dropna().isin([0, 1]).all()

print("PASS: Required columns verified")
print("PASS: Delivery risk labels verified")
print("========== STEP 02 COMPLETE ==========")
