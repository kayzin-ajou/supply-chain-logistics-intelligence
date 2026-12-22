from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

DATA = Path("dashboard/data")
OUT = Path("reports/figures")

TEAL = "#0D9488"
DARK = "#24313A"
RED = "#DC2626"
GRAY = "#94A3B8"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
    "axes.titleweight": "bold",
    "text.color": DARK
})

def save(fig, ax, filename, title):
    ax.set_title(
        title, loc="left",
        fontsize=17, pad=20
    )

    fig.text(
        0.08, 0.02,
        "Source: DataCo Smart Supply Chain",
        fontsize=9, color="#64748B"
    )

    fig.tight_layout(rect=[0, 0.06, 1, 1])

    path = OUT / f"{filename}.png"

    fig.savefig(
        path, dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    assert path.stat().st_size > 1000
    print(f"PASS: {path.name}")

# 22. Delay burden
df = pd.read_csv(
    DATA / "logistics_priority.csv"
).sort_values("delay_burden_share_pct")

fig, ax = plt.subplots(figsize=(10, 5))

ax.barh(
    df["shipping_mode"],
    df["delay_burden_share_pct"],
    color=TEAL
)

ax.xaxis.set_major_formatter(
    mtick.PercentFormatter(100)
)

ax.set_xlabel("Share of positive item-delay days")

save(
    fig, ax,
    "22_shipping_delay_burden",
    "Shipping Delay Burden by Mode"
)

# 23. Product sales Pareto
df = pd.read_csv(
    DATA / "profit_product_pareto.csv"
).sort_values("sales_rank")

fig, ax = plt.subplots(figsize=(12, 6))

ax.bar(
    df["sales_rank"],
    df["net_sales"]/1e6,
    color=TEAL
)

ax.set_ylabel("Net sales ($M)")
ax.set_xlabel("Product sales rank")

ax2 = ax.twinx()

ax2.plot(
    df["sales_rank"],
    df["cumulative_sales_pct"],
    color=DARK, linewidth=2
)

ax2.axhline(
    80, color=RED,
    linestyle="--"
)

ax2.set_ylim(0, 105)
ax2.set_ylabel("Cumulative sales share")

ax2.yaxis.set_major_formatter(
    mtick.PercentFormatter(100)
)

save(
    fig, ax,
    "23_product_pareto",
    "Product Revenue Concentration"
)

# 24. ABC classification
df = pd.read_csv(
    DATA / "profit_abc_summary.csv"
)

fig, ax = plt.subplots(figsize=(9, 5))

x = np.arange(len(df))

ax.bar(
    x-0.18,
    df["sales_share_pct"],
    width=0.36,
    color=TEAL,
    label="Sales share"
)

ax.bar(
    x+0.18,
    df["products"]/df["products"].sum()*100,
    width=0.36,
    color=GRAY,
    label="Product share"
)

ax.set_xticks(x)
ax.set_xticklabels(df["abc_class"])

ax.yaxis.set_major_formatter(
    mtick.PercentFormatter(100)
)

ax.legend(frameon=False)

save(
    fig, ax,
    "24_product_abc",
    "ABC Product Portfolio Analysis"
)

# 25. Recorded loss drivers
df = pd.read_csv(
    DATA / "profit_loss_drivers.csv"
).head(10).sort_values("recorded_loss_amount")

fig, ax = plt.subplots(figsize=(11, 6))

ax.barh(
    df["category_name"],
    df["recorded_loss_amount"]/1000,
    color=RED
)

ax.set_xlabel("Recorded loss amount ($K)")

save(
    fig, ax,
    "25_category_loss_drivers",
    "Top 10 Categories by Recorded Loss"
)

# 26. Product profitability matrix
df = pd.read_csv(
    DATA / "profit_product.csv"
)

df = df.dropna(
    subset=["net_sales", "profit_margin_pct"]
)

fig, ax = plt.subplots(figsize=(11, 6))

ax.scatter(
    df["net_sales"],
    df["profit_margin_pct"],
    s=np.clip(
        np.sqrt(df["item_records"])*2,
        15, 250
    ),
    c=np.where(
        df["profit_margin_pct"] < 0,
        RED, TEAL
    ),
    alpha=0.65
)

ax.set_xscale("log")
ax.axhline(12, color=DARK, linestyle="--")
ax.set_xlabel("Recorded net sales (log scale)")
ax.set_ylabel("Profit margin (%)")
ax.grid(alpha=0.15)

save(
    fig, ax,
    "26_product_profitability_matrix",
    "Product Sales and Profitability Matrix"
)

print("========== ADVANCED VISUALIZATIONS COMPLETE ==========")
