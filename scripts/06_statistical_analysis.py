from pathlib import Path
import duckdb
import pandas as pd
import numpy as np
from scipy import stats
import json

DB = Path("database/supply_chain.duckdb")
OUT = Path("reports/python_eda")
DASH = Path("dashboard/data")

OUT.mkdir(parents=True, exist_ok=True)
DASH.mkdir(parents=True, exist_ok=True)

ALPHA = 0.05

con = duckdb.connect(str(DB), read_only=True)

print("========== 1. ORDER-LEVEL DATA ==========")

orders = con.execute("""
    SELECT
        order_id,
        ANY_VALUE(market) AS market,
        ANY_VALUE(shipping_mode) AS shipping_mode,
        ANY_VALUE(customer_segment) AS customer_segment,
        COUNT(*) AS item_records,
        SUM(net_sales) AS net_sales,
        SUM(profit) AS recorded_profit,
        AVG(discount_pct) AS avg_discount_pct,
        100.0 * SUM(profit) /
            NULLIF(SUM(net_sales), 0) AS profit_margin_pct,
        MAX(is_late) AS is_late,
        MAX(is_canceled) AS is_canceled,
        AVG(shipping_delay_days) AS delay_days,
        COUNT(DISTINCT market) AS market_count,
        COUNT(DISTINCT shipping_mode) AS mode_count,
        COUNT(DISTINCT customer_segment) AS segment_count,
        COUNT(DISTINCT is_late) AS late_label_count,
        COUNT(DISTINCT is_canceled) AS canceled_label_count
    FROM analytics.v_supply_chain
    GROUP BY order_id
""").fetchdf()

con.close()

assert orders["order_id"].is_unique
assert len(orders) == 65752

consistent = (
    orders["market_count"].eq(1) &
    orders["mode_count"].eq(1) &
    orders["segment_count"].eq(1) &
    orders["late_label_count"].eq(1) &
    orders["canceled_label_count"].eq(1)
)

excluded = int((~consistent).sum())

orders = orders.loc[consistent].copy()

eligible = orders[
    orders["is_canceled"].eq(0)
].copy()

print(f"Unique orders: 65,752")
print(f"Inconsistent orders excluded: {excluded:,}")
print(f"Consistent orders: {len(orders):,}")
print(f"Non-canceled orders: {len(eligible):,}")
print(f"Order-level late rate: {eligible['is_late'].mean():.2%}")

results = []

def save_result(
    test_id, question, method,
    statistic, p_value, effect_size,
    effect_metric, sample_size
):
    results.append({
        "test_id": test_id,
        "business_question": question,
        "method": method,
        "statistic": float(statistic),
        "p_value": float(p_value),
        "effect_size": float(effect_size),
        "effect_metric": effect_metric,
        "sample_size": int(sample_size)
    })

def chi_square(test_id, column, question):
    table = pd.crosstab(
        eligible[column],
        eligible["is_late"]
    )

    chi2, p, dof, expected = stats.chi2_contingency(table)

    n = table.to_numpy().sum()

    v = np.sqrt(
        chi2 / (n * min(
            table.shape[0]-1,
            table.shape[1]-1
        ))
    )

    assert expected.min() >= 5

    save_result(
        test_id, question,
        "Chi-square independence",
        chi2, p, v, "Cramer's V", n
    )

    table.to_csv(
        OUT / f"{test_id.lower()}_contingency.csv"
    )

    print(f"{test_id}: chi2={chi2:.4f}, p={p:.4e}, V={v:.4f}")

def kruskal(test_id, data, group, value, question):
    samples = [
        g[value].dropna().to_numpy()
        for _, g in data.groupby(group)
    ]

    samples = [s for s in samples if len(s) > 0]

    h, p = stats.kruskal(*samples)

    n = sum(len(s) for s in samples)
    k = len(samples)

    effect = max(0, (h-k+1)/(n-k))

    save_result(
        test_id, question,
        "Kruskal-Wallis",
        h, p, effect,
        "Epsilon squared", n
    )

    print(f"{test_id}: H={h:.4f}, p={p:.4e}, effect={effect:.4f}")

print("\n========== 2. HYPOTHESIS TESTING ==========")

# H1
chi_square(
    "H1",
    "shipping_mode",
    "Association between shipping mode and late delivery"
)

# H2
chi_square(
    "H2",
    "market",
    "Association between market and late delivery"
)

# H3
kruskal(
    "H3",
    eligible,
    "customer_segment",
    "profit_margin_pct",
    "Profit margin differences across customer segments"
)

# H4
kruskal(
    "H4",
    eligible,
    "shipping_mode",
    "delay_days",
    "Shipping delay differences across shipping modes"
)

# H5
sample = eligible[
    ["avg_discount_pct", "profit_margin_pct"]
].dropna()

rho, p = stats.spearmanr(
    sample["avg_discount_pct"],
    sample["profit_margin_pct"]
)

save_result(
    "H5",
    "Association between discount rate and profit margin",
    "Spearman correlation",
    rho, p, rho,
    "Spearman rho",
    len(sample)
)

print(f"H5: rho={rho:.4f}, p={p:.4e}")

# H6
late = eligible.loc[
    eligible["is_late"].eq(1),
    "recorded_profit"
].dropna()

not_late = eligible.loc[
    eligible["is_late"].eq(0),
    "recorded_profit"
].dropna()

u, p = stats.mannwhitneyu(
    late, not_late,
    alternative="two-sided",
    method="asymptotic"
)

effect = 2*u/(len(late)*len(not_late))-1

save_result(
    "H6",
    "Order profit differences by late delivery status",
    "Mann-Whitney U",
    u, p, effect,
    "Rank-biserial correlation",
    len(late)+len(not_late)
)

print(f"H6: U={u:.4f}, p={p:.4e}, effect={effect:.4f}")

print("\n========== 3. MULTIPLE TEST CORRECTION ==========")

result = pd.DataFrame(results)

# Holm-Bonferroni adjustment
p_values = result["p_value"].to_numpy()

idx = np.argsort(p_values)
m = len(p_values)

adjusted_sorted = np.maximum.accumulate(
    (m-np.arange(m))*p_values[idx]
)

adjusted = np.empty(m)
adjusted[idx] = np.minimum(adjusted_sorted, 1)

result["adjusted_p_value"] = adjusted

result["significant"] = (
    result["adjusted_p_value"] < ALPHA
)

result["decision"] = np.where(
    result["significant"],
    "Reject H0",
    "Fail to reject H0"
)

result["analysis_grain"] = "Order"
result["population"] = "Consistent non-canceled orders"

print(result[[
    "test_id",
    "method",
    "adjusted_p_value",
    "effect_size",
    "decision"
]].to_string(index=False))

print("\n========== 4. CONFIDENCE INTERVALS ==========")

def wilson(successes, n, confidence=0.95):
    z = stats.norm.ppf(
        1-(1-confidence)/2
    )

    p = successes/n
    denom = 1+z*z/n

    center = (
        p+z*z/(2*n)
    )/denom

    half = (
        z*np.sqrt(
            p*(1-p)/n + z*z/(4*n*n)
        )
    )/denom

    return center-half, center+half

intervals = []

for mode, group in eligible.groupby("shipping_mode"):
    n = len(group)
    late_count = int(group["is_late"].sum())

    low, high = wilson(late_count, n)

    intervals.append({
        "shipping_mode": mode,
        "orders": n,
        "late_orders": late_count,
        "late_rate_pct": 100*late_count/n,
        "ci_lower_pct": 100*low,
        "ci_upper_pct": 100*high
    })

intervals = pd.DataFrame(intervals).sort_values(
    "late_rate_pct", ascending=False
)

print(intervals.round(4).to_string(index=False))

print("\n========== 5. SHIPPING LABEL AUDIT ==========")

audit = (
    eligible.groupby("shipping_mode")
    .agg(
        orders=("order_id", "size"),
        late_rate=("is_late", "mean"),
        min_delay=("delay_days", "min"),
        max_delay=("delay_days", "max"),
        avg_delay=("delay_days", "mean")
    )
    .reset_index()
)

audit["late_rate_pct"] = audit.pop("late_rate")*100

print(audit.round(4).to_string(index=False))

label_mismatches = int(
    (
        eligible["is_late"] !=
        eligible["delay_days"].gt(0).astype(int)
    ).sum()
)

print(f"Delay rule label mismatches: {label_mismatches:,}")

print("\n========== 6. EXPORT RESULTS ==========")

result.to_csv(
    OUT / "hypothesis_testing.csv",
    index=False
)

result.to_csv(
    DASH / "hypothesis_testing.csv",
    index=False
)

intervals.to_csv(
    DASH / "shipping_confidence_intervals.csv",
    index=False
)

audit.to_csv(
    DASH / "shipping_label_audit.csv",
    index=False
)

summary = {
    "total_tests": len(result),
    "significant_tests": int(result["significant"].sum()),
    "alpha": ALPHA,
    "correction": "Holm-Bonferroni",
    "analysis_grain": "Order",
    "source_orders": 65752,
    "inconsistent_orders_excluded": excluded,
    "eligible_orders": len(eligible),
    "order_level_late_rate_pct": round(
        float(eligible["is_late"].mean()*100), 4
    ),
    "delay_rule_label_mismatches": label_mismatches,
    "causal_interpretation": False,
    "validation": "passed"
}

(OUT / "statistical_summary.json").write_text(
    json.dumps(summary, indent=2)
)

assert len(result) == 6
assert result["p_value"].between(0, 1).all()
assert result["adjusted_p_value"].between(0, 1).all()
assert np.isfinite(result["effect_size"]).all()
assert len(intervals) == 4

print("\nPASS: Six hypothesis tests completed")
print("PASS: Multiple testing correction applied")
print("PASS: Effect sizes calculated")
print("PASS: Confidence intervals generated")
print("PASS: Shipping label audit completed")
print("========== STEP 07 COMPLETE ==========")
