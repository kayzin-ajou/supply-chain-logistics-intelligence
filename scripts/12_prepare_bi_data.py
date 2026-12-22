from pathlib import Path
import pandas as pd
import json
import shutil

DATA = Path("dashboard/data")
TABLEAU = Path("dashboard/tableau")
POWERBI = Path("dashboard/powerbi")

TABLEAU.mkdir(parents=True, exist_ok=True)
POWERBI.mkdir(parents=True, exist_ok=True)

files = {
    "Executive_KPIs": "kpi_summary",
    "Monthly_Performance": "monthly_performance",
    "Yearly_Performance": "yearly_performance",
    "Market_Performance": "market_performance",
    "Country_Performance": "country_performance",
    "Region_Performance": "region_performance",
    "Category_Performance": "category_performance",
    "Product_Performance": "product_performance",
    "Customer_Segments": "segment_performance",
    "Shipping_Performance": "shipping_performance",
    "Delivery_Status": "delivery_status_summary",
    "Logistics_Priority": "logistics_priority",
    "Market_Shipping": "logistics_market_shipping",
    "Monthly_Shipping": "logistics_monthly_shipping",
    "Shipping_Delay": "logistics_delay_distribution",
    "Profit_Category": "profit_category",
    "Profit_Product": "profit_product",
    "Discount_Profitability": "profit_discount_band",
    "Product_Pareto": "profit_product_pareto",
    "ABC_Classification": "profit_abc_summary",
    "Loss_Drivers": "profit_loss_drivers",
    "Statistical_Tests": "hypothesis_testing",
    "Shipping_Confidence": "shipping_confidence_intervals",
    "ML_Model_Metrics": "ml_model_metrics",
    "ML_Feature_Importance": "ml_feature_importance",
    "ML_Shipping_Risk": "ml_shipping_risk_summary",
    "Business_Insights": "business_insights"
}

path = TABLEAU / "Supply_Chain_BI_Data.xlsx"

forbidden = {
    "customer_id",
    "customer_email",
    "customer_password",
    "customer_fname",
    "customer_lname",
    "customer_street",
    "order_item_id",
    "order_id"
}

print("========== 1. BUILD BI DATA ==========")

with pd.ExcelWriter(
    path, engine="xlsxwriter"
) as writer:

    for sheet, source in files.items():

        df = pd.read_csv(DATA / f"{source}.csv")

        assert len(df) > 0
        assert not forbidden.intersection(df.columns)

        df.to_excel(
            writer,
            sheet_name=sheet,
            index=False
        )

        print(f"PASS: {sheet:<28} {len(df):>6,}")

    stats = json.loads(
        Path(
            "reports/python_eda/statistical_summary.json"
        ).read_text()
    )

    ml = json.loads(
        (DATA / "ml_summary.json").read_text()
    )

    order_kpis = pd.DataFrame([{
        "total_orders": stats["source_orders"],
        "eligible_orders": stats["eligible_orders"],
        "order_late_rate_pct":
            stats["order_level_late_rate_pct"],
        "selected_ml_model": ml["selected_ml_model"],
        "preferred_candidate": ml["preferred_candidate"],
        "test_roc_auc": ml["test_metrics"]["roc_auc"],
        "test_f1": ml["test_metrics"]["f1"]
    }])

    order_kpis.to_excel(
        writer,
        sheet_name="Order_ML_KPIs",
        index=False
    )

print("\n========== 2. POWER BI DATA ==========")

shutil.copy2(
    path,
    POWERBI / path.name
)

print("PASS: Power BI compatible workbook")

print("\n========== 3. VALIDATION ==========")

book = pd.ExcelFile(path)

assert len(book.sheet_names) == len(files)+1

for sheet in book.sheet_names:

    df = pd.read_excel(path, sheet_name=sheet)

    assert len(df) > 0
    assert not forbidden.intersection(df.columns)

print(f"BI data sheets: {len(book.sheet_names)}")
print(f"Workbook size: {path.stat().st_size/1024:.2f} KB")

print("PASS: All worksheets verified")
print("PASS: No direct customer identifiers")
print("========== BI DATA PREPARATION COMPLETE ==========")
