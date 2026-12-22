from pathlib import Path
import json

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dashboard" / "data"
APP = ROOT / "app" / "app.py"

PAGES = [
    "Executive Overview",
    "Sales Intelligence",
    "Logistics Intelligence",
    "Profitability Intelligence",
    "Statistical Analysis",
    "Predictive Intelligence",
    "Business Insights",
    "Project Documentation"
]


def test_dashboard_datasets():
    files = list(DATA.glob("*.csv"))
    assert len(files) == 45
    for path in files:
        assert not pd.read_csv(path).empty


def test_executive_kpis():
    k = pd.read_csv(DATA / "kpi_summary.csv").iloc[0]
    assert k["item_records"] == 180519
    assert k["orders"] == 65752
    assert k["customers"] == 20652
    assert abs(k["net_sales"] - 33054402.38) < 0.02
    assert abs(k["recorded_profit"] - 3966902.97) < 0.02


def test_model_summary():
    p = ROOT / "reports/python_eda/ml_summary.json"
    d = json.loads(p.read_text())
    assert d["selected_ml_model"] == "Gradient Boosting"
    assert d["test_orders"] == 9471
    assert 0.77 < d["test_metrics"]["roc_auc"] < 0.78


def test_shipping_risk():
    d = pd.read_csv(DATA / "ml_shipping_risk_summary.csv")
    assert d["orders"].sum() == 9471
    for col in [
        "actual_late_rate",
        "predicted_late_rate",
        "predicted_high_risk_rate"
    ]:
        assert d[col].between(0, 1).all()


def test_reports():
    assert (
        ROOT / "dashboard/powerbi/Supply_Chain_Intelligence.pdf"
    ).stat().st_size > 1000

    assert (
        ROOT / "reports/excel/Supply_Chain_Business_Analytics_Report.xlsx"
    ).stat().st_size > 1000


@pytest.mark.parametrize("page", PAGES)
def test_streamlit_page(page):
    at = AppTest.from_file(
        str(APP), default_timeout=60
    ).run()

    assert not at.exception

    at.sidebar.radio[0].set_value(page).run()

    assert not at.exception, str(at.exception)
    assert not at.error, str(at.error)
    assert any(t.value == page for t in at.title)


def test_model_prediction():
    import joblib

    model = joblib.load(
        ROOT / "models/delivery_risk_model.joblib"
    )

    if isinstance(model, dict):
        model = next(
            v for v in model.values()
            if hasattr(v, "predict_proba")
        )

    meta = json.loads(
        (ROOT / "reports/python_eda/ml_summary.json")
        .read_text()
    )

    region = pd.read_csv(
        DATA / "region_performance.csv"
    ).iloc[0]

    row = {
        "market": region["market"],
        "order_region": region["order_region"],
        "customer_segment": "Consumer",
        "shipping_mode": "Standard Class",
        "payment_type": "DEBIT",
        "item_count": 3,
        "total_quantity": 5,
        "product_count": 2,
        "category_count": 1,
        "gross_sales": 500.0,
        "avg_discount_pct": 10.0,
        "avg_unit_price": 100.0,
        "order_month": 6,
        "order_weekday": 2,
        "order_hour": 12,
        "is_weekend": 0
    }

    x = pd.DataFrame(
        [row], columns=meta["features"]
    )

    p = model.predict_proba(x)
    assert p.shape == (1, 2)
    assert abs(p.sum() - 1) < 1e-8
    assert ((p >= 0) & (p <= 1)).all()

    print("PASS: Model prediction", p)
