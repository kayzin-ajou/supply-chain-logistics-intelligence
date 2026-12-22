from pathlib import Path
import duckdb
import pandas as pd
import numpy as np
import joblib
import json
import time

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    HistGradientBoostingClassifier
)
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    roc_curve,
    precision_recall_curve
)
from sklearn.inspection import permutation_importance

SEED = 42

OUT = Path("dashboard/data")
REPORT = Path("reports/python_eda")
MODELS = Path("models")

for path in [OUT, REPORT, MODELS]:
    path.mkdir(parents=True, exist_ok=True)

print("========== 1. BUILD ORDER-LEVEL FEATURES ==========")

con = duckdb.connect(
    "database/supply_chain.duckdb",
    read_only=True
)

df = con.execute("""
    SELECT
        order_id,
        MIN(order_date) AS order_date,
        ANY_VALUE(market) AS market,
        ANY_VALUE(order_region) AS order_region,
        ANY_VALUE(customer_segment) AS customer_segment,
        ANY_VALUE(shipping_mode) AS shipping_mode,
        ANY_VALUE(payment_type) AS payment_type,
        COUNT(*) AS item_count,
        SUM(quantity) AS total_quantity,
        COUNT(DISTINCT product_id) AS product_count,
        COUNT(DISTINCT category_name) AS category_count,
        SUM(gross_sales) AS gross_sales,
        AVG(discount_pct) AS avg_discount_pct,
        AVG(unit_price) AS avg_unit_price,
        MAX(is_late) AS target,
        MAX(is_canceled) AS is_canceled
    FROM analytics.v_supply_chain
    GROUP BY order_id
    ORDER BY order_date, order_id
""").fetchdf()

con.close()

assert df["order_id"].is_unique

df = df[df["is_canceled"].eq(0)].copy()

df["order_date"] = pd.to_datetime(df["order_date"])

df["order_month"] = df["order_date"].dt.month
df["order_weekday"] = df["order_date"].dt.dayofweek
df["order_hour"] = df["order_date"].dt.hour
df["is_weekend"] = (
    df["order_weekday"] >= 5
).astype(int)

df = df.sort_values(
    ["order_date", "order_id"]
).reset_index(drop=True)

assert len(df) == 62897
assert df["target"].isin([0, 1]).all()

categorical = [
    "market",
    "order_region",
    "customer_segment",
    "shipping_mode",
    "payment_type"
]

numerical = [
    "item_count",
    "total_quantity",
    "product_count",
    "category_count",
    "gross_sales",
    "avg_discount_pct",
    "avg_unit_price",
    "order_month",
    "order_weekday",
    "order_hour",
    "is_weekend"
]

features = categorical + numerical

forbidden = {
    "actual_shipping_days",
    "shipping_date",
    "shipping_delay_days",
    "delivery_status",
    "delivery_performance",
    "order_status",
    "profit",
    "is_canceled",
    "is_late",
    "target",
    "order_id",
    "customer_id"
}

assert not forbidden.intersection(features)

print(f"Eligible orders: {len(df):,}")
print(f"Features: {len(features)}")
print("PASS: Post-outcome features excluded")

print("\n========== 2. CHRONOLOGICAL SPLIT ==========")

n = len(df)

cut1 = df.iloc[int(n*0.70)]["order_date"].normalize()
cut2 = df.iloc[int(n*0.85)]["order_date"].normalize()

# Seven-day gap to reduce unresolved outcome overlap.
gap = pd.Timedelta(days=7)

train = df[
    df["order_date"] < cut1-gap
].copy()

valid = df[
    (df["order_date"] >= cut1) &
    (df["order_date"] < cut2-gap)
].copy()

test = df[
    df["order_date"] >= cut2
].copy()

assert train["order_date"].max() < valid["order_date"].min()
assert valid["order_date"].max() < test["order_date"].min()

assert not set(train["order_id"]) & set(valid["order_id"])
assert not set(train["order_id"]) & set(test["order_id"])
assert not set(valid["order_id"]) & set(test["order_id"])

splits = []

for name, part in [
    ("Train", train),
    ("Validation", valid),
    ("Test", test)
]:
    assert part["target"].nunique() == 2

    splits.append({
        "split": name,
        "orders": len(part),
        "start_date": str(part["order_date"].min()),
        "end_date": str(part["order_date"].max()),
        "late_rate_pct": float(part["target"].mean()*100)
    })

split_df = pd.DataFrame(splits)

print(split_df.to_string(index=False))

split_df.to_csv(
    OUT / "ml_data_split.csv",
    index=False
)

purged_orders = n-len(train)-len(valid)-len(test)

print(f"Purged boundary orders: {purged_orders:,}")

print("\n========== 3. MODEL TRAINING ==========")

def preprocess(cols):

    cats = [c for c in categorical if c in cols]
    nums = [c for c in numerical if c in cols]

    return ColumnTransformer([
        (
            "categorical",
            Pipeline([
                ("imputer", SimpleImputer(
                    strategy="most_frequent"
                )),
                ("encoder", OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False
                ))
            ]),
            cats
        ),
        (
            "numerical",
            Pipeline([
                ("imputer", SimpleImputer(
                    strategy="median"
                )),
                ("scaler", StandardScaler())
            ]),
            nums
        )
    ])

def make_models():

    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=SEED
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=120,
            max_depth=10,
            min_samples_leaf=20,
            n_jobs=2,
            random_state=SEED
        ),
        "Gradient Boosting": HistGradientBoostingClassifier(
            max_iter=120,
            max_leaf_nodes=15,
            learning_rate=0.07,
            random_state=SEED
        )
    }

def evaluate(name, experiment, split, y, probability):

    prediction = (probability >= 0.5).astype(int)

    return {
        "model": name,
        "experiment": experiment,
        "split": split,
        "accuracy": accuracy_score(y, prediction),
        "balanced_accuracy": balanced_accuracy_score(
            y, prediction
        ),
        "precision": precision_score(
            y, prediction, zero_division=0
        ),
        "recall": recall_score(
            y, prediction, zero_division=0
        ),
        "f1": f1_score(
            y, prediction, zero_division=0
        ),
        "roc_auc": roc_auc_score(y, probability),
        "average_precision": average_precision_score(
            y, probability
        ),
        "brier_score": brier_score_loss(y, probability)
    }

results = []
trained = {}

# Majority-class probability baseline
dummy = DummyClassifier(strategy="prior")

dummy.fit(
    train[features],
    train["target"]
)

trained[("Baseline", "Dummy Baseline")] = (
    dummy, features
)

# Shipping-mode historical probability baseline
mode_rates = train.groupby(
    "shipping_mode"
)["target"].mean()

global_rate = float(train["target"].mean())

for name, part in [
    ("Validation", valid),
    ("Test", test)
]:
    probability = dummy.predict_proba(
        part[features]
    )[:, 1]

    results.append(evaluate(
        "Dummy Baseline",
        "Baseline",
        name,
        part["target"],
        probability
    ))

    probability = (
        part["shipping_mode"]
        .map(mode_rates)
        .fillna(global_rate)
        .to_numpy()
    )

    results.append(evaluate(
        "Shipping Mode Baseline",
        "Baseline",
        name,
        part["target"],
        probability
    ))

experiments = {
    "Full Features": features,
    "Without Shipping Mode": [
        c for c in features
        if c != "shipping_mode"
    ]
}

for experiment, cols in experiments.items():

    for name, estimator in make_models().items():

        started = time.time()

        pipeline = Pipeline([
            ("preprocess", preprocess(cols)),
            ("classifier", estimator)
        ])

        pipeline.fit(
            train[cols],
            train["target"]
        )

        trained[(experiment, name)] = (
            pipeline, cols
        )

        for split, part in [
            ("Validation", valid),
            ("Test", test)
        ]:
            probability = pipeline.predict_proba(
                part[cols]
            )[:, 1]

            results.append(evaluate(
                name,
                experiment,
                split,
                part["target"],
                probability
            ))

        print(
            f"PASS: {experiment} | {name} | "
            f"{time.time()-started:.1f}s"
        )

print("\n========== 4. MODEL COMPARISON ==========")

metrics = pd.DataFrame(results)

metrics.to_csv(
    OUT / "ml_model_metrics.csv",
    index=False
)

metrics.to_csv(
    REPORT / "ml_model_metrics.csv",
    index=False
)

print(metrics[[
    "experiment",
    "model",
    "split",
    "accuracy",
    "f1",
    "roc_auc",
    "average_precision"
]].round(4).to_string(index=False))

print("\n========== 5. MODEL SELECTION ==========")

candidates = metrics[
    (metrics["split"] == "Validation") &
    (metrics["experiment"] == "Full Features")
].sort_values(
    ["roc_auc", "brier_score"],
    ascending=[False, True]
)

best_name = str(candidates.iloc[0]["model"])

best_model, best_features = trained[
    ("Full Features", best_name)
]

probability = best_model.predict_proba(
    test[best_features]
)[:, 1]

prediction = (probability >= 0.5).astype(int)

selected_test = evaluate(
    best_name,
    "Full Features",
    "Test",
    test["target"],
    probability
)

baseline_test = metrics[
    (metrics["model"] == "Shipping Mode Baseline") &
    (metrics["split"] == "Test")
].iloc[0]

baseline_valid = metrics[
    (metrics["model"] == "Shipping Mode Baseline") &
    (metrics["split"] == "Validation")
].iloc[0]

validation_gain = float(
    candidates.iloc[0]["roc_auc"] -
    baseline_valid["roc_auc"]
)

test_gain = float(
    selected_test["roc_auc"] -
    baseline_test["roc_auc"]
)

# Practical preference: simple baseline if ML adds
# less than 0.005 validation ROC-AUC.
recommended = (
    best_name if validation_gain >= 0.005
    else "Shipping Mode Baseline"
)

print(f"Selected ML model: {best_name}")
print(f"Test ROC-AUC: {selected_test['roc_auc']:.4f}")
print(f"Test F1: {selected_test['f1']:.4f}")
print(f"Validation AUC gain vs mode baseline: {validation_gain:.4f}")
print(f"Test AUC gain vs mode baseline: {test_gain:.4f}")
print(f"Preferred candidate: {recommended}")

print("\n========== 6. MODEL EXPLAINABILITY ==========")

importance_sample = valid.sample(
    n=min(5000, len(valid)),
    random_state=SEED
)

importance = permutation_importance(
    best_model,
    importance_sample[best_features],
    importance_sample["target"],
    scoring="roc_auc",
    n_repeats=5,
    random_state=SEED,
    n_jobs=1
)

importance_df = pd.DataFrame({
    "feature": best_features,
    "importance": importance.importances_mean,
    "importance_std": importance.importances_std
}).sort_values(
    "importance",
    ascending=False
)

importance_df.to_csv(
    OUT / "ml_feature_importance.csv",
    index=False
)

print(importance_df.round(5).to_string(index=False))

print("\n========== 7. EVALUATION EXPORTS ==========")

cm = confusion_matrix(
    test["target"],
    prediction,
    labels=[0, 1]
)

pd.DataFrame(
    cm,
    index=["Actual Not Late", "Actual Late"],
    columns=["Predicted Not Late", "Predicted Late"]
).to_csv(
    OUT / "ml_confusion_matrix.csv"
)

roc_rows = []
pr_rows = []

for name, model, cols in [
    (
        name,
        trained[("Full Features", name)][0],
        features
    )
    for name in make_models()
]:
    prob = model.predict_proba(
        test[cols]
    )[:, 1]

    fpr, tpr, _ = roc_curve(
        test["target"], prob
    )

    for x, y in zip(fpr, tpr):
        roc_rows.append({
            "model": name,
            "fpr": x,
            "tpr": y
        })

    precision, recall, _ = precision_recall_curve(
        test["target"], prob
    )

    for x, y in zip(recall, precision):
        pr_rows.append({
            "model": name,
            "recall": x,
            "precision": y
        })

pd.DataFrame(roc_rows).to_csv(
    OUT / "ml_roc_curves.csv",
    index=False
)

pd.DataFrame(pr_rows).to_csv(
    OUT / "ml_precision_recall_curves.csv",
    index=False
)

risk = pd.DataFrame({
    "shipping_mode": test["shipping_mode"].to_numpy(),
    "actual": test["target"].to_numpy(),
    "predicted_probability": probability,
    "prediction": prediction
})

risk_summary = risk.groupby(
    "shipping_mode"
).agg(
    orders=("actual", "size"),
    actual_late_rate=("actual", "mean"),
    predicted_late_rate=("predicted_probability", "mean"),
    predicted_high_risk_rate=("prediction", "mean")
).reset_index()

risk_summary.to_csv(
    OUT / "ml_shipping_risk_summary.csv",
    index=False
)

print("\n========== 8. SAVE MODEL ARTIFACTS ==========")

joblib.dump(
    best_model,
    MODELS / "delivery_risk_model.joblib",
    compress=3
)

reloaded = joblib.load(
    MODELS / "delivery_risk_model.joblib"
)

check = reloaded.predict_proba(
    test[best_features].head(100)
)[:, 1]

assert np.allclose(
    check, probability[:100]
)

summary = {
    "selected_ml_model": best_name,
    "preferred_candidate": recommended,
    "selection_metric": "Validation ROC-AUC",
    "selection_minimum_gain": 0.005,
    "source_orders": n,
    "train_orders": len(train),
    "validation_orders": len(valid),
    "test_orders": len(test),
    "purged_orders": purged_orders,
    "features": best_features,
    "test_metrics": selected_test,
    "shipping_mode_baseline_test_auc": float(
        baseline_test["roc_auc"]
    ),
    "validation_auc_gain": validation_gain,
    "test_auc_gain": test_gain,
    "shipping_mode_baseline_rates": {
        str(k): float(v)
        for k, v in mode_rates.items()
    },
    "global_baseline_rate": global_rate,
    "decision_threshold": 0.5,
    "target": "Late delivery among non-canceled orders",
    "validation": "passed"
}

for path in [
    MODELS / "delivery_risk_metadata.json",
    OUT / "ml_summary.json",
    REPORT / "ml_summary.json"
]:
    path.write_text(
        json.dumps(summary, indent=2)
    )

assert len(metrics) == 16
assert metrics["roc_auc"].between(0, 1).all()
assert cm.sum() == len(test)

print("\nPASS: Three ML algorithms evaluated")
print("PASS: Two baseline models evaluated")
print("PASS: Shipping-mode ablation completed")
print("PASS: Temporal split verified")
print("PASS: Model serialization verified")
print("PASS: Evaluation datasets exported")
print("========== STEP 10 COMPLETE ==========")
