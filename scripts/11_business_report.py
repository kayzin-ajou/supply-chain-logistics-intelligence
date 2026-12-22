from pathlib import Path
import pandas as pd
import json
import zipfile
import xlsxwriter

DATA = Path("dashboard/data")
REPORT = Path("reports/python_eda")
OUT = Path("reports/excel")
OUT.mkdir(parents=True, exist_ok=True)

TEAL = "#0D9488"
DARK = "#24313A"
GRAY = "#64748B"
LIGHT = "#F0FDFA"
RED = "#DC2626"

def load(name):
    return pd.read_csv(DATA / f"{name}.csv")

kpi = load("kpi_summary").iloc[0]

stat = json.loads(
    (REPORT / "statistical_summary.json").read_text()
)

ml = json.loads(
    (DATA / "ml_summary.json").read_text()
)

logistics = json.loads(
    (REPORT / "logistics_profitability_summary.json").read_text()
)

abc = load("profit_abc_summary")
a = abc.loc[abc["abc_class"].eq("A")].iloc[0]

priority = load("logistics_priority")

volume = priority.sort_values(
    "volume_priority_rank"
).iloc[0]

burden = priority.sort_values(
    "delay_priority_rank"
).iloc[0]

test = ml["test_metrics"]

print("========== 1. BUSINESS INSIGHTS ==========")

insights = [
    {
        "area": "Financial Performance",
        "finding": (
            f"Recorded net sales reached "
            f"${kpi['net_sales']:,.2f}, with a "
            f"{kpi['profit_margin_pct']:.2f}% margin."
        ),
        "recommendation": (
            "Monitor sales growth and margin together."
        ),
        "priority": "High"
    },
    {
        "area": "Delivery Performance",
        "finding": (
            f"{stat['order_level_late_rate_pct']:.2f}% "
            "of non-canceled orders were late."
        ),
        "recommendation": (
            "Investigate delivery scheduling and "
            "service-level compliance."
        ),
        "priority": "High"
    },
    {
        "area": "First Class Audit",
        "finding": (
            "All 9,602 eligible First Class orders "
            "were exactly one day late."
        ),
        "recommendation": (
            "Audit scheduling rules and dataset generation "
            "before attributing delays to operations."
        ),
        "priority": "High"
    },
    {
        "area": "Late Volume",
        "finding": (
            f"{volume['shipping_mode']} accounts for "
            f"{volume['late_volume_share_pct']:.2f}% "
            "of late item records."
        ),
        "recommendation": (
            "Prioritize high-volume delay investigations."
        ),
        "priority": "High"
    },
    {
        "area": "Delay Burden",
        "finding": (
            f"{burden['shipping_mode']} accounts for "
            f"{burden['delay_burden_share_pct']:.2f}% "
            "of positive item-delay days."
        ),
        "recommendation": (
            "Investigate causes of extended delays."
        ),
        "priority": "High"
    },
    {
        "area": "Product Concentration",
        "finding": (
            f"{int(a['products'])} products generate "
            f"{a['sales_share_pct']:.2f}% of recorded sales."
        ),
        "recommendation": (
            "Review supply continuity for Class A products."
        ),
        "priority": "High"
    },
    {
        "area": "Recorded Losses",
        "finding": (
            f"${logistics['recorded_loss_amount']:,.2f} "
            "in negative recorded profit."
        ),
        "recommendation": (
            "Review loss-making categories and transactions."
        ),
        "priority": "High"
    },
    {
        "area": "Statistical Evidence",
        "finding": (
            f"{stat['significant_tests']} of "
            f"{stat['total_tests']} tests remained significant "
            "after Holm correction."
        ),
        "recommendation": (
            "Prioritize effect sizes and avoid causal claims."
        ),
        "priority": "Medium"
    },
    {
        "area": "Predictive Intelligence",
        "finding": (
            f"{ml['selected_ml_model']} achieved "
            f"test ROC-AUC {test['roc_auc']:.4f}. "
            f"Preferred candidate: {ml['preferred_candidate']}."
        ),
        "recommendation": (
            "Validate on independent operational data "
            "before deployment."
        ),
        "priority": "Medium"
    }
]

insight_df = pd.DataFrame(insights)

insight_df.to_csv(
    DATA / "business_insights.csv",
    index=False
)

limitations = [
    "Financial totals include canceled records.",
    "Recorded sales are not recognized accounting revenue.",
    "The primary item-level late rate excludes canceled items.",
    "Order-level and item-level metrics are not interchangeable.",
    "Distinct order and customer counts are non-additive.",
    "2018 contains January only.",
    "Statistical associations do not establish causation.",
    "Repeated customer orders may violate independence assumptions.",
    "First Class patterns may reflect dataset-specific rules.",
    "ML evaluation excludes canceled orders retrospectively.",
    "Model performance is not externally validated.",
    "Actual transportation costs and inventory levels are unavailable.",
    "Recorded negative profit is not necessarily avoidable loss.",
    "No real-world operational savings have been demonstrated."
]

lines = [
    "# Supply Chain & Logistics Intelligence",
    "",
    "## Executive Business Insights",
    "",
    "Analysis period: January 2015 – January 2018.",
    ""
]

for row in insights:
    lines.extend([
        f"### {row['area']}",
        "",
        row["finding"],
        "",
        f"**Recommendation:** {row['recommendation']}",
        "",
        f"Priority: {row['priority']}",
        ""
    ])

lines.extend([
    "## Analytical Limitations",
    ""
])

lines.extend(f"- {x}" for x in limitations)

lines.extend([
    "",
    "## Data Source",
    "",
    "DataCo Smart Supply Chain Dataset",
    "",
    "https://data.mendeley.com/datasets/8gx2fvg2k6/5"
])

Path("docs").mkdir(exist_ok=True)

Path("docs/business_insights.md").write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print(insight_df.to_string(index=False))

print("\nPASS: Business insights generated")

print("\n========== 2. CREATE EXCEL WORKBOOK ==========")

path = OUT / "Supply_Chain_Business_Analytics_Report.xlsx"

wb = xlsxwriter.Workbook(str(path))

wb.set_properties({
    "title": "Supply Chain & Logistics Intelligence",
    "subject": "Executive Business Analytics",
    "author": "Kay Zin",
    "company": "Analytics Portfolio",
    "comments": "DataCo Smart Supply Chain analysis"
})

title = wb.add_format({
    "bold": True,
    "font_size": 22,
    "font_color": "white",
    "bg_color": TEAL,
    "valign": "vcenter"
})

subtitle = wb.add_format({
    "font_size": 11,
    "font_color": GRAY,
    "valign": "vcenter"
})

header = wb.add_format({
    "bold": True,
    "font_color": "white",
    "bg_color": TEAL,
    "text_wrap": True,
    "valign": "vcenter"
})

body = wb.add_format({
    "font_color": DARK,
    "valign": "vcenter"
})

wrap = wb.add_format({
    "font_color": DARK,
    "text_wrap": True,
    "valign": "vcenter"
})

number = wb.add_format({
    "num_format": "#,##0",
    "font_color": DARK
})

money = wb.add_format({
    "num_format": '$#,##0.00;[Red]($#,##0.00)',
    "font_color": DARK
})

pct = wb.add_format({
    "num_format": '0.00"%"',
    "font_color": DARK
})

decimal = wb.add_format({
    "num_format": "0.0000",
    "font_color": DARK
})

pvalue = wb.add_format({
    "num_format": "0.000E+00",
    "font_color": DARK
})

kpi_label = wb.add_format({
    "font_color": GRAY,
    "bg_color": LIGHT,
    "bold": True,
    "align": "center",
    "valign": "vcenter"
})

def kpi_format(fmt):
    return wb.add_format({
        "font_size": 22,
        "bold": True,
        "font_color": TEAL,
        "bg_color": LIGHT,
        "align": "center",
        "valign": "vcenter",
        "num_format": fmt
    })

dash = wb.add_worksheet("Executive Dashboard")
dash.hide_gridlines(2)
dash.set_tab_color(TEAL)
dash.set_column("A:L", 12)
dash.set_default_row(20)
dash.set_row(0, 36)

dash.merge_range(
    "A1:L2",
    "SUPPLY CHAIN & LOGISTICS INTELLIGENCE",
    title
)

dash.merge_range(
    "A3:L3",
    "Executive Dashboard | January 2015 – January 2018",
    subtitle
)

cards = [
    ("A5:D5", "A6:D7", "RECORDED NET SALES",
     kpi["net_sales"], '$0.00,,"M"'),

    ("E5:H5", "E6:H7", "RECORDED PROFIT",
     kpi["recorded_profit"], '$0.00,,"M"'),

    ("I5:L5", "I6:L7", "PROFIT MARGIN",
     kpi["profit_margin_pct"], '0.00"%"'),

    ("A9:D9", "A10:D11", "TOTAL ORDERS",
     kpi["orders"], "#,##0"),

    ("E9:H9", "E10:H11", "ORDER-LEVEL LATE RATE",
     stat["order_level_late_rate_pct"], '0.00"%"'),

    ("I9:L9", "I10:L11", "PRODUCTS",
     kpi["products"], "#,##0")
]

for label_range, value_range, label, value, fmt in cards:
    dash.merge_range(
        label_range, label, kpi_label
    )

    dash.merge_range(
        value_range,
        float(value),
        kpi_format(fmt)
    )

print("\n========== 3. CREATE ANALYSIS SHEETS ==========")

sheets = {}
frames = {}

def get_format(column, value):

    if isinstance(value, str):
        return body

    if column in [
        "p_value", "adjusted_p_value"
    ]:
        return pvalue

    if column.endswith("_pct"):
        return pct

    if column in [
        "net_sales", "gross_sales",
        "recorded_profit", "discounts",
        "avg_order_value", "recorded_loss_amount",
        "positive_profit_amount",
        "late_associated_sales",
        "associated_net_sales"
    ]:
        return money

    if column in [
        "roc_auc", "accuracy", "f1",
        "precision", "recall",
        "average_precision", "effect_size",
        "importance", "importance_std",
        "brier_score", "balanced_accuracy"
    ]:
        return decimal

    if column.endswith("_rate"):
        return decimal

    if column.startswith("avg_"):
        return decimal

    if isinstance(value, (int, float)):
        return number if float(value).is_integer() else decimal

    return body

def add_sheet(name, df):

    ws = wb.add_worksheet(name)
    ws.hide_gridlines(2)
    ws.set_tab_color(TEAL)
    ws.freeze_panes(3, 1)

    sheets[name] = ws
    frames[name] = df

    last = max(1, len(df.columns)-1)

    ws.merge_range(
        0, 0, 0, last,
        name.upper(),
        title
    )

    ws.set_row(0, 32)

    ws.write(
        1, 0,
        "DataCo Smart Supply Chain",
        subtitle
    )

    ws.set_row(2, 32)

    for j, col in enumerate(df.columns):

        ws.write(
            2, j,
            col.replace("_", " ").title(),
            header
        )

        max_len = max(
            len(str(col)),
            int(df[col].astype(str).str.len().max())
            if len(df) else 0
        )

        width = min(
            48,
            max(14, max_len+3)
        )

        ws.set_column(j, j, width)

    for i, row in enumerate(
        df.itertuples(index=False, name=None),
        start=3
    ):

        for j, value in enumerate(row):

            col = df.columns[j]

            if pd.isna(value):
                ws.write_blank(i, j, None, body)
                continue

            if hasattr(value, "item"):
                value = value.item()

            fmt = get_format(col, value)

            if isinstance(value, str) and len(value) > 45:
                fmt = wrap
                ws.set_row(i, 45)

            if isinstance(value, str):
                ws.write_string(i, j, value, fmt)
            else:
                ws.write(i, j, value, fmt)

    if len(df):
        ws.autofilter(
            2, 0,
            len(df)+2,
            len(df.columns)-1
        )

        ws.conditional_format(
            3, 0,
            len(df)+2,
            len(df.columns)-1,
            {
                "type": "formula",
                "criteria": "=MOD(ROW(),2)=0",
                "format": wb.add_format({
                    "bg_color": "#F8FAFC"
                })
            }
        )

    for metric in [
        "late_rate_pct",
        "profit_margin_pct",
        "loss_rate_pct"
    ]:
        if metric in df.columns and len(df):
            j = df.columns.get_loc(metric)

            ws.conditional_format(
                3, j, len(df)+2, j,
                {
                    "type": "data_bar",
                    "bar_color": (
                        RED if metric != "profit_margin_pct"
                        else TEAL
                    )
                }
            )

    print(f"PASS: {name:<28} {len(df):>6,} rows")

add_sheet("Business Insights", insight_df)

sheets["Business Insights"].set_column("B:C", 65)

for i in range(3, len(insight_df)+3):
    sheets["Business Insights"].set_row(i, 60)

mapping = {
    "KPI Summary": "kpi_summary",
    "Monthly Performance": "monthly_performance",
    "Yearly Performance": "yearly_performance",
    "Market Performance": "market_performance",
    "Country Performance": "country_performance",
    "Region Performance": "region_performance",
    "Category Performance": "category_performance",
    "Product Performance": "product_performance",
    "Department Performance": "department_performance",
    "Customer Segments": "segment_performance",
    "Shipping Performance": "shipping_performance",
    "Delivery Status": "delivery_status_summary",
    "Logistics Priority": "logistics_priority",
    "Market Shipping": "logistics_market_shipping",
    "Regional Shipping": "logistics_region_shipping",
    "Monthly Shipping": "logistics_monthly_shipping",
    "Shipping Delay": "logistics_delay_distribution",
    "Profit by Category": "profit_category",
    "Profit by Product": "profit_product",
    "Discount Profitability": "profit_discount_band",
    "Order Status Profit": "profit_order_status",
    "Product Pareto": "profit_product_pareto",
    "ABC Classification": "profit_abc_summary",
    "Loss Drivers": "profit_loss_drivers",
    "Statistical Tests": "hypothesis_testing",
    "Confidence Intervals": "shipping_confidence_intervals",
    "Shipping Label Audit": "shipping_label_audit",
    "ML Model Metrics": "ml_model_metrics",
    "ML Feature Importance": "ml_feature_importance",
    "ML Data Split": "ml_data_split",
    "ML Shipping Risk": "ml_shipping_risk_summary"
}

for name, source in mapping.items():
    add_sheet(name, load(source))

add_sheet(
    "ML Confusion Matrix",
    load("ml_confusion_matrix")
)

add_sheet(
    "ML Summary",
    pd.DataFrame([
        {
            "metric": "Selected ML Model",
            "value": ml["selected_ml_model"]
        },
        {
            "metric": "Preferred Candidate",
            "value": ml["preferred_candidate"]
        },
        {
            "metric": "Test ROC-AUC",
            "value": test["roc_auc"]
        },
        {
            "metric": "Test F1",
            "value": test["f1"]
        },
        {
            "metric": "Mode Baseline Test AUC",
            "value": ml["shipping_mode_baseline_test_auc"]
        },
        {
            "metric": "Validation AUC Gain",
            "value": ml["validation_auc_gain"]
        },
        {
            "metric": "Test AUC Gain",
            "value": ml["test_auc_gain"]
        }
    ])
)

add_sheet(
    "Methodology",
    pd.DataFrame({
        "analytical_limitations": limitations
    })
)

sheets["Methodology"].set_column("A:A", 100)

add_sheet(
    "Data Source",
    pd.DataFrame([
        {
            "field": "Dataset",
            "value": "DataCo Smart Supply Chain Dataset"
        },
        {
            "field": "Source URL",
            "value": "https://data.mendeley.com/datasets/8gx2fvg2k6/5"
        },
        {
            "field": "Analysis Period",
            "value": "2015-01-01 to 2018-01-31"
        },
        {
            "field": "Analysis Grain",
            "value": "Order item and order"
        },
        {
            "field": "License",
            "value": "Verify source license before public distribution"
        }
    ])
)

print("\n========== 4. EXECUTIVE CHARTS ==========")

def chart_series(
    sheet, label, metric, chart_type,
    chart_title, position, percentage=False
):

    df = frames[sheet]

    c = df.columns.get_loc(label)
    v = df.columns.get_loc(metric)

    chart = wb.add_chart({
        "type": chart_type
    })

    series = {
        "name": metric.replace("_", " ").title(),
        "categories": [
            sheet, 3, c,
            len(df)+2, c
        ],
        "values": [
            sheet, 3, v,
            len(df)+2, v
        ],
        "fill": {"color": TEAL},
        "border": {"none": True}
    }

    if chart_type == "line":
        series["line"] = {
            "color": TEAL,
            "width": 2.5
        }

    chart.add_series(series)

    chart.set_title({
        "name": chart_title,
        "name_font": {
            "size": 12,
            "color": DARK
        }
    })

    chart.set_legend({"none": True})

    chart.set_chartarea({
        "border": {"none": True},
        "fill": {"color": "white"}
    })

    chart.set_plotarea({
        "border": {"none": True}
    })

    if percentage:
        axis = {
            "min": 0,
            "max": 100,
            "num_format": '0"%"'
        }

        if chart_type == "bar":
            chart.set_x_axis(axis)
        else:
            chart.set_y_axis(axis)

    chart.set_size({
        "width": 490,
        "height": 300
    })

    dash.insert_chart(position, chart)

    print(f"PASS: {chart_title}")

chart_series(
    "Monthly Performance",
    "year_month", "net_sales",
    "line",
    "Monthly Recorded Net Sales",
    "A14"
)

chart_series(
    "Market Performance",
    "market", "net_sales",
    "bar",
    "Net Sales by Market",
    "G14"
)

chart_series(
    "Confidence Intervals",
    "shipping_mode", "late_rate_pct",
    "bar",
    "Order-Level Late Delivery Rate",
    "A30",
    percentage=True
)

chart_series(
    "ABC Classification",
    "abc_class", "sales_share_pct",
    "column",
    "ABC Product Sales Contribution",
    "G30",
    percentage=True
)

dash.merge_range(
    "A46:L46",
    "PREDICTIVE INTELLIGENCE",
    title
)

dash.merge_range(
    "A48:L48",
    f"Selected ML model: {ml['selected_ml_model']}",
    body
)

dash.merge_range(
    "A49:L49",
    f"Preferred candidate: {ml['preferred_candidate']}",
    body
)

dash.merge_range(
    "A50:F50",
    f"Test ROC-AUC: {test['roc_auc']:.4f}",
    body
)

dash.merge_range(
    "G50:L50",
    f"Test F1: {test['f1']:.4f}",
    body
)

dash.merge_range(
    "A52:L52",
    "Financial totals include canceled records.",
    subtitle
)

dash.merge_range(
    "A53:L53",
    "Delivery rates exclude canceled records.",
    subtitle
)

dash.merge_range(
    "A54:L54",
    "Source: DataCo Smart Supply Chain Dataset",
    subtitle
)

dash.set_landscape()
dash.fit_to_pages(1, 1)
dash.set_paper(9)
dash.print_area("A1:L54")

wb.close()

print("\n========== 5. VALIDATE EXCEL REPORT ==========")

assert path.exists()
assert path.stat().st_size > 10000

with zipfile.ZipFile(path) as z:

    assert z.testzip() is None

    names = z.namelist()

    worksheets = [
        x for x in names
        if x.startswith("xl/worksheets/sheet")
        and x.endswith(".xml")
    ]

    charts = [
        x for x in names
        if x.startswith("xl/charts/chart")
        and x.endswith(".xml")
    ]

assert len(worksheets) == len(sheets)+1
assert len(charts) == 4

manifest = {
    "workbook": str(path),
    "worksheets": len(worksheets),
    "excel_charts": len(charts),
    "business_insights": len(insights),
    "file_size_mb": round(
        path.stat().st_size/1024**2, 3
    ),
    "validation": "passed"
}

(REPORT / "excel_report_manifest.json").write_text(
    json.dumps(manifest, indent=2)
)

print(json.dumps(manifest, indent=2))

print("\nPASS: Executive dashboard generated")
print("PASS: Analysis worksheets generated")
print("PASS: Native Excel charts generated")
print("PASS: Workbook integrity verified")
print("========== STEPS 11 & 12 COMPLETE ==========")
