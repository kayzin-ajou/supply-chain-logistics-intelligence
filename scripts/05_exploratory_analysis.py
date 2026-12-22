from pathlib import Path
import duckdb
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import json

DB = Path("database/supply_chain.duckdb")
DATA = Path("dashboard/data")
FIG = Path("reports/figures")
REPORT = Path("reports/python_eda")

FIG.mkdir(parents=True, exist_ok=True)
REPORT.mkdir(parents=True, exist_ok=True)

TEAL = "#0D9488"
DARK = "#24313A"
RED = "#DC2626"
AMBER = "#D97706"
GRAY = "#94A3B8"
LIGHT = "#E2E8F0"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 15,
    "axes.labelsize": 10,
    "text.color": DARK,
    "axes.labelcolor": DARK,
    "xtick.color": DARK,
    "ytick.color": DARK,
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "grid.color": LIGHT,
    "grid.alpha": 0.7
})

con = duckdb.connect(str(DB), read_only=True)

def load(name):
    return pd.read_csv(DATA / f"{name}.csv")

def query(sql):
    return con.execute(sql).fetchdf()

def money(x, pos=None):
    if abs(x) >= 1_000_000:
        return f"${x/1_000_000:.1f}M"
    if abs(x) >= 1_000:
        return f"${x/1_000:.0f}K"
    return f"${x:,.0f}"

def finish(fig, ax, name, title, subtitle=""):
    fig.suptitle(
        title, x=0.08, y=0.98,
        ha="left", fontsize=17,
        fontweight="bold", color=DARK
    )

    if subtitle:
        fig.text(
            0.08, 0.925, subtitle,
            fontsize=10, color="#64748B"
        )

    fig.text(
        0.08, 0.015,
        "Source: DataCo Smart Supply Chain | 2015–Jan 2018",
        fontsize=8, color="#64748B"
    )

    fig.tight_layout(rect=[0.03, 0.05, 0.98, 0.89])

    path = FIG / f"{name}.png"

    fig.savefig(
        path, dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print(f"PASS: {path.name}")

def horizontal(
    df, label, metric, name, title,
    subtitle="", currency=False,
    percent=False, top=10
):
    data = (
        df.nlargest(top, metric)
        .sort_values(metric)
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    labels = data[label].astype(str).str.slice(0, 45)

    colors = [
        RED if x < 0 else TEAL
        for x in data[metric]
    ]

    bars = ax.barh(
        labels, data[metric],
        color=colors, height=0.65
    )

    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.margins(x=0.22)

    if currency:
        ax.xaxis.set_major_formatter(
            mtick.FuncFormatter(money)
        )

    if percent:
        ax.xaxis.set_major_formatter(
            mtick.PercentFormatter(100)
        )

    for bar, value in zip(bars, data[metric]):
        text = (
            money(value) if currency else
            f"{value:.1f}%" if percent else
            f"{value:,.0f}"
        )

        ax.annotate(
            text,
            (value, bar.get_y()+bar.get_height()/2),
            xytext=(5 if value >= 0 else -5, 0),
            textcoords="offset points",
            va="center",
            ha="left" if value >= 0 else "right",
            fontsize=9
        )

    finish(fig, ax, name, title, subtitle)

print("========== LOAD ANALYTICS DATA ==========")

monthly = load("monthly_performance")
yearly = load("yearly_performance")
market = load("market_performance")
country = load("country_performance")
region = load("region_performance")
category = load("category_performance")
product = load("product_performance")
department = load("department_performance")
segment = load("segment_performance")
shipping = load("shipping_performance")
status = load("delivery_status_summary")

monthly["date"] = pd.to_datetime(
    monthly["year_month"] + "-01"
)

monthly = monthly.sort_values("date")

print("========== GENERATE VISUALIZATIONS ==========")

# 01. Monthly net sales
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(
    monthly["date"], monthly["net_sales"],
    color=TEAL, linewidth=2
)
ax.fill_between(
    monthly["date"], monthly["net_sales"],
    alpha=0.10, color=TEAL
)
ax.yaxis.set_major_formatter(
    mtick.FuncFormatter(money)
)
ax.grid(axis="y")

finish(
    fig, ax, "01_monthly_net_sales",
    "Monthly Recorded Net Sales",
    "Discount-adjusted sales across all records"
)

# 02. Monthly profit
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(
    monthly["date"], monthly["recorded_profit"],
    color=DARK, linewidth=2
)
ax.yaxis.set_major_formatter(
    mtick.FuncFormatter(money)
)
ax.grid(axis="y")

finish(
    fig, ax, "02_monthly_profit",
    "Monthly Recorded Profit"
)

# 03. Monthly order volume
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(
    monthly["date"], monthly["orders"],
    color=TEAL, linewidth=2
)
ax.grid(axis="y")
ax.set_ylabel("Unique orders")

finish(
    fig, ax, "03_monthly_orders",
    "Monthly Order Volume"
)

# 04. Monthly late delivery rate
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(
    monthly["date"], monthly["late_rate_pct"],
    color=RED, linewidth=2
)
ax.axhline(
    57.29, color=GRAY,
    linestyle="--", label="Overall rate"
)
ax.yaxis.set_major_formatter(
    mtick.PercentFormatter(100)
)
ax.set_ylim(0, 100)
ax.legend(frameon=False)
ax.grid(axis="y")

finish(
    fig, ax, "04_monthly_late_rate",
    "Monthly Late Delivery Rate",
    "Non-canceled order item records"
)

# 05–15. Business performance comparisons
specs = [
    (market, "market", "net_sales",
     "05_market_sales", "Net Sales by Market", True, False),

    (market, "market", "recorded_profit",
     "06_market_profit", "Profit by Market", True, False),

    (country, "order_country", "net_sales",
     "07_country_sales", "Top 10 Countries by Net Sales", True, False),

    (region, "order_region", "net_sales",
     "08_region_sales", "Top 10 Regions by Net Sales", True, False),

    (category, "category_name", "net_sales",
     "09_category_sales", "Top 10 Product Categories", True, False),

    (product, "product_name", "net_sales",
     "10_product_sales", "Top 10 Products by Net Sales", True, False),

    (product, "product_name", "recorded_profit",
     "11_product_profit", "Top 10 Products by Profit", True, False),

    (department, "department_name", "net_sales",
     "12_department_sales", "Top Departments by Net Sales", True, False),

    (segment, "customer_segment", "net_sales",
     "13_customer_segment", "Net Sales by Customer Segment", True, False),

    (shipping, "shipping_mode", "late_rate_pct",
     "14_shipping_late_rate", "Late Delivery Rate by Shipping Mode", False, True),

    (shipping, "shipping_mode", "late_items",
     "15_shipping_late_volume", "Late Item Volume by Shipping Mode", False, False)
]

for df, label, metric, name, title, cur, pct in specs:
    horizontal(
        df, label, metric, name, title,
        currency=cur, percent=pct
    )

# 16. Delivery status distribution
fig, ax = plt.subplots(figsize=(9, 6))

colors = {
    "Late": RED,
    "Early": TEAL,
    "On Time": DARK,
    "Canceled": GRAY
}

ax.pie(
    status["item_records"],
    labels=status["delivery_performance"],
    colors=[
        colors.get(x, GRAY)
        for x in status["delivery_performance"]
    ],
    autopct="%1.1f%%",
    startangle=90,
    wedgeprops={
        "width": 0.42,
        "edgecolor": "white"
    }
)

ax.text(
    0, 0, "180,519\nItems",
    ha="center", va="center",
    fontsize=15, fontweight="bold"
)

finish(
    fig, ax, "16_delivery_status",
    "Delivery Status Distribution",
    "All order item records"
)

# 17. Actual vs scheduled shipping
fig, ax = plt.subplots(figsize=(10, 5))

x = np.arange(len(shipping))

ax.bar(
    x-0.18,
    shipping["avg_actual_shipping_days"],
    width=0.36, color=TEAL,
    label="Actual"
)

ax.bar(
    x+0.18,
    shipping["avg_scheduled_shipping_days"],
    width=0.36, color=GRAY,
    label="Scheduled"
)

ax.set_xticks(x)
ax.set_xticklabels(shipping["shipping_mode"])
ax.set_ylabel("Average days")
ax.legend(frameon=False)
ax.grid(axis="y")
ax.set_axisbelow(True)

finish(
    fig, ax, "17_shipping_days",
    "Actual vs Scheduled Shipping Days",
    "Non-canceled order item records"
)

# 18. Shipping delay distribution
delay = query("""
    SELECT
        shipping_delay_days,
        COUNT(*) AS item_records
    FROM analytics.fact_order_items
    WHERE is_canceled = 0
    GROUP BY shipping_delay_days
    ORDER BY shipping_delay_days
""")

fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    delay["shipping_delay_days"],
    delay["item_records"],
    color=[
        RED if x > 0 else TEAL
        for x in delay["shipping_delay_days"]
    ]
)

ax.axvline(0, color=DARK, linestyle="--")
ax.set_xlabel("Actual minus scheduled days")
ax.set_ylabel("Order items")
ax.grid(axis="y")

finish(
    fig, ax, "18_shipping_delay_distribution",
    "Distribution of Shipping Delays"
)

delay.to_csv(
    REPORT / "shipping_delay_distribution.csv",
    index=False
)

# 19. Discount and profitability
discount = query("""
    SELECT
        CASE
            WHEN discount_pct < 5 THEN '0–<5%'
            WHEN discount_pct < 10 THEN '5–<10%'
            WHEN discount_pct < 15 THEN '10–<15%'
            WHEN discount_pct < 20 THEN '15–<20%'
            ELSE '20%+'
        END AS discount_band,
        FLOOR(LEAST(discount_pct, 20)/5) AS band_order,
        COUNT(*) AS item_records,
        SUM(net_sales) AS net_sales,
        SUM(profit) AS recorded_profit,
        100.0 * SUM(profit) /
            NULLIF(SUM(net_sales), 0) AS profit_margin_pct,
        100.0 * AVG(is_loss) AS loss_rate_pct
    FROM analytics.fact_order_items
    GROUP BY 1, 2
    ORDER BY 2
""")

fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    discount["discount_band"],
    discount["profit_margin_pct"],
    color=TEAL
)

ax.yaxis.set_major_formatter(
    mtick.PercentFormatter(100)
)
ax.grid(axis="y")

finish(
    fig, ax, "19_discount_profitability",
    "Profit Margin by Discount Band",
    "Descriptive association, not causal impact"
)

discount.to_csv(
    REPORT / "discount_profitability.csv",
    index=False
)

# 20. Market and shipping mode heatmap
heat = query("""
    SELECT
        market,
        shipping_mode,
        100.0 * AVG(is_late) AS late_rate_pct
    FROM analytics.v_supply_chain
    WHERE is_canceled = 0
    GROUP BY market, shipping_mode
""")

pivot = heat.pivot(
    index="market",
    columns="shipping_mode",
    values="late_rate_pct"
)

fig, ax = plt.subplots(figsize=(10, 6))

im = ax.imshow(
    pivot.values,
    cmap="RdYlGn_r",
    vmin=0, vmax=100,
    aspect="auto"
)

ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(pivot.columns)
ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels(pivot.index)

for i in range(len(pivot.index)):
    for j in range(len(pivot.columns)):
        value = pivot.iloc[i, j]
        if pd.notna(value):
            ax.text(
                j, i, f"{value:.1f}%",
                ha="center", va="center",
                color="white" if value > 80 else DARK,
                fontweight="bold"
            )

fig.colorbar(im, ax=ax, label="Late rate (%)")

finish(
    fig, ax, "20_market_shipping_heatmap",
    "Late Delivery Risk by Market and Shipping Mode",
    "Non-canceled order item records"
)

heat.to_csv(
    REPORT / "market_shipping_heatmap.csv",
    index=False
)

print("\n========== NUMERICAL SUMMARY ==========")

numeric = query("""
    SELECT
        gross_sales,
        net_sales,
        profit,
        quantity,
        discount_pct,
        actual_shipping_days,
        scheduled_shipping_days,
        shipping_delay_days
    FROM analytics.fact_order_items
""")

numeric.describe().T.to_csv(
    REPORT / "numerical_summary.csv"
)

numeric.corr().to_csv(
    REPORT / "correlation_matrix.csv"
)

print(numeric.describe().round(2).to_string())

print("\n========== VERIFY OUTPUTS ==========")

files = sorted(FIG.glob("*.png"))

assert len(files) == 20, len(files)
assert all(p.stat().st_size > 1000 for p in files)

manifest = {
    "visualizations": len(files),
    "source_records": len(numeric),
    "files": [p.name for p in files],
    "validation": "passed"
}

(REPORT / "eda_manifest.json").write_text(
    json.dumps(manifest, indent=2)
)

con.close()

print("PASS: 20 analytical visualizations")
print("PASS: Numerical summary generated")
print("PASS: Correlation matrix generated")
print("PASS: EDA manifest generated")
print("========== STEP 06 COMPLETE ==========")
