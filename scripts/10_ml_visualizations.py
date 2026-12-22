from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

DATA = Path("dashboard/data")
OUT = Path("reports/figures")

TEAL = "#0D9488"
DARK = "#24313A"
GRAY = "#94A3B8"
RED = "#DC2626"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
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
        "DataCo Supply Chain | Held-out temporal test evaluation",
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

# 27. Model comparison
df = pd.read_csv(DATA / "ml_model_metrics.csv")

test = df[df["split"].eq("Test")].copy()

test["label"] = (
    test["model"] + " | " + test["experiment"]
)

test = test.sort_values("roc_auc")

fig, ax = plt.subplots(figsize=(12, 7))

ax.barh(
    test["label"],
    test["roc_auc"],
    color=[
        TEAL if x == "Full Features"
        else GRAY if x == "Baseline"
        else DARK
        for x in test["experiment"]
    ]
)

ax.axvline(
    0.5, color=RED,
    linestyle="--"
)

ax.set_xlim(0, 1.1)

for i, v in enumerate(test["roc_auc"]):
    ax.text(v+0.015, i, f"{v:.4f}", va="center")

ax.set_xlabel("ROC-AUC")

save(
    fig, ax,
    "27_ml_model_comparison",
    "Late Delivery Risk Model Comparison"
)

# 28. ROC curves
roc = pd.read_csv(DATA / "ml_roc_curves.csv")

fig, ax = plt.subplots(figsize=(8, 7))

for (name, group), color in zip(
    roc.groupby("model"),
    [TEAL, DARK, GRAY]
):
    ax.plot(
        group["fpr"],
        group["tpr"],
        label=name,
        color=color,
        linewidth=2
    )

ax.plot(
    [0, 1], [0, 1],
    color=RED,
    linestyle="--"
)

ax.set_xlabel("False positive rate")
ax.set_ylabel("True positive rate")
ax.legend(frameon=False)

save(
    fig, ax,
    "28_ml_roc_curves",
    "ROC Curve Comparison"
)

# 29. Confusion matrix
cm = pd.read_csv(
    DATA / "ml_confusion_matrix.csv",
    index_col=0
)

fig, ax = plt.subplots(figsize=(8, 6))

im = ax.imshow(
    cm.values,
    cmap="GnBu"
)

ax.set_xticks([0, 1])
ax.set_xticklabels(["Not Late", "Late"])
ax.set_yticks([0, 1])
ax.set_yticklabels(["Not Late", "Late"])

for i in range(2):
    for j in range(2):
        value = cm.iloc[i, j]

        ax.text(
            j, i,
            f"{value:,}",
            ha="center",
            va="center",
            fontsize=20,
            fontweight="bold",
            color=(
                "white"
                if value > cm.values.max()/2
                else DARK
            )
        )

ax.set_xlabel("Predicted label")
ax.set_ylabel("Actual label")

fig.colorbar(im, ax=ax)

save(
    fig, ax,
    "29_ml_confusion_matrix",
    "Selected ML Model Confusion Matrix"
)

# 30. Feature importance
df = pd.read_csv(
    DATA / "ml_feature_importance.csv"
).head(12).sort_values("importance")

fig, ax = plt.subplots(figsize=(10, 6))

ax.barh(
    df["feature"],
    df["importance"],
    color=[
        TEAL if x >= 0 else GRAY
        for x in df["importance"]
    ]
)

ax.axvline(0, color=DARK)

ax.set_xlabel("Validation ROC-AUC decrease after permutation")

save(
    fig, ax,
    "30_ml_feature_importance",
    "Delivery Risk Feature Importance"
)

print("========== ML VISUALIZATIONS COMPLETE ==========")
