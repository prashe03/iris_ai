"""Train and benchmark Scikit-learn tabular models on Ronald Fisher's Iris dataset."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import (
    ARTIFACTS_DIR,
    DATA_DIR,
    PLOTS_DIR,
    SPECIES_KEYS,
    TABULAR_CSV_PATH,
    TABULAR_METRICS_PATH,
    TABULAR_MODEL_PATH,
)

FEATURE_COLUMNS = ["sepal_length", "sepal_width", "petal_length", "petal_width"]


def save_plots(
    df: pd.DataFrame,
    best_name: str,
    cm: np.ndarray,
    comparisons: list[dict],
) -> dict[str, str]:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.sans-serif": ["DejaVu Sans"],
            "axes.edgecolor": "#DDD6FE",
            "axes.linewidth": 1.0,
        }
    )

    # 1. Confusion Matrix plot
    fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=160)
    im = ax.imshow(cm, cmap="Purples")
    ax.set_xticks(range(3))
    ax.set_yticks(range(3))
    labels = ["Setosa", "Versicolor", "Virginica"]
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlabel("Predicted Species", fontsize=10, color="#312E81")
    ax.set_ylabel("True Species", fontsize=10, color="#312E81")
    ax.set_title(f"Tabular Test Confusion Matrix ({best_name})", fontsize=11, fontweight="bold", color="#1E1B4B")
    thresh = cm.max() / 2.0 if cm.max() > 0 else 0.5
    for i in range(3):
        for j in range(3):
            ax.text(
                j,
                i,
                str(cm[i, j]),
                ha="center",
                va="center",
                color="white" if cm[i, j] > thresh else "#1E1B4B",
                fontsize=12,
                fontweight="bold",
            )
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    cm_path = PLOTS_DIR / "tabular_confusion_matrix.png"
    fig.savefig(cm_path)
    plt.close(fig)

    # 2. Model comparison bar plot
    fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=160)
    names = [c["model_name"] for c in comparisons]
    cv_scores = [c["cv_accuracy_mean"] * 100 for c in comparisons]
    test_scores = [c["test_accuracy"] * 100 for c in comparisons]
    x = np.arange(len(names))
    w = 0.35
    ax.bar(x - w / 2, cv_scores, width=w, label="5-Fold CV Accuracy (%)", color="#7C3AED")
    ax.bar(x + w / 2, test_scores, width=w, label="Held-out Test Accuracy (%)", color="#3B82F6")
    ax.set_ylim(80, 103)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=9)
    ax.set_ylabel("Accuracy (%)", fontsize=10, color="#312E81")
    ax.set_title("Scikit-learn Tabular Model Benchmark", fontsize=11, fontweight="bold", color="#1E1B4B")
    ax.legend(frameon=False, fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    cmp_path = PLOTS_DIR / "tabular_model_comparison.png"
    fig.savefig(cmp_path)
    plt.close(fig)

    # 3. Feature box/violin summary plot
    fig, axes = plt.subplots(2, 2, figsize=(8.2, 6.2), dpi=160)
    palette = {"setosa": "#7C3AED", "versicolor": "#4F46E5", "virginica": "#2563EB"}
    pretty = {
        "sepal_length": "Sepal Length (cm)",
        "sepal_width": "Sepal Width (cm)",
        "petal_length": "Petal Length (cm)",
        "petal_width": "Petal Width (cm)",
    }
    for ax, col in zip(axes.flat, FEATURE_COLUMNS):
        data_by_sp = [df[df["species"] == sp][col].values for sp in SPECIES_KEYS]
        bp = ax.boxplot(data_by_sp, tick_labels=["Setosa", "Versicolor", "Virginica"], patch_artist=True)
        for patch, sp in zip(bp["boxes"], SPECIES_KEYS):
            patch.set_facecolor(palette[sp])
            patch.set_alpha(0.55)
        ax.set_title(pretty[col], fontsize=10, fontweight="bold", color="#1E1B4B")
        ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.suptitle("Fisher's Iris Dataset Feature Distributions", fontsize=12, fontweight="bold", color="#1E1B4B")
    fig.tight_layout()
    dist_path = PLOTS_DIR / "tabular_feature_distributions.png"
    fig.savefig(dist_path)
    plt.close(fig)

    return {
        "confusion_matrix": "/static/plots/tabular_confusion_matrix.png",
        "model_comparison": "/static/plots/tabular_model_comparison.png",
        "feature_distributions": "/static/plots/tabular_feature_distributions.png",
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    iris = load_iris(as_frame=True)
    df = iris.frame.copy()
    df.columns = FEATURE_COLUMNS + ["target"]
    df["species"] = df["target"].map(lambda idx: SPECIES_KEYS[idx])
    df[["sepal_length", "sepal_width", "petal_length", "petal_width", "species"]].to_csv(
        TABULAR_CSV_PATH, index=False
    )

    X = df[FEATURE_COLUMNS]
    y = df["target"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    candidates = {
        "Logistic Regression": Pipeline(
            [("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, C=2.0, random_state=42))]
        ),
        "SVM (RBF Kernel)": Pipeline(
            [("scaler", StandardScaler()), ("clf", SVC(kernel="rbf", C=1.5, probability=True, random_state=42))]
        ),
        "Linear Discriminant Analysis": Pipeline(
            [("scaler", StandardScaler()), ("clf", LinearDiscriminantAnalysis())]
        ),
        "Gaussian Naive Bayes": Pipeline(
            [("scaler", StandardScaler()), ("clf", GaussianNB())]
        ),
        "K-Nearest Neighbors": Pipeline(
            [("scaler", StandardScaler()), ("clf", KNeighborsClassifier(n_neighbors=5))]
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    comparisons = []
    trained_models = {}

    for name, pipe in candidates.items():
        cv_scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="accuracy")
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        test_acc = float(accuracy_score(y_test, y_pred))
        test_f1 = float(f1_score(y_test, y_pred, average="macro"))
        comparisons.append(
            {
                "model_name": name,
                "cv_accuracy_mean": round(float(cv_scores.mean()), 4),
                "cv_accuracy_std": round(float(cv_scores.std()), 4),
                "test_accuracy": round(test_acc, 4),
                "test_macro_f1": round(test_f1, 4),
            }
        )
        trained_models[name] = pipe

    # Select best model prioritizing CV mean accuracy, then test accuracy, then Logistic Regression interpretability on tie
    best_entry = max(
        comparisons,
        key=lambda c: (c["cv_accuracy_mean"], c["test_accuracy"], 1 if c["model_name"] == "Logistic Regression" else 0),
    )
    best_name = best_entry["model_name"]
    best_model = trained_models[best_name]

    y_pred_best = best_model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred_best)
    report = classification_report(y_test, y_pred_best, target_names=SPECIES_KEYS, output_dict=True)

    # Compute per-species feature statistics across full dataset (for educational range cards & explanations)
    species_stats = {}
    for sp in SPECIES_KEYS:
        sub = df[df["species"] == sp]
        species_stats[sp] = {}
        for col in FEATURE_COLUMNS:
            species_stats[sp][col] = {
                "mean": round(float(sub[col].mean()), 3),
                "std": round(float(sub[col].std(ddof=1)), 3),
                "min": round(float(sub[col].min()), 2),
                "max": round(float(sub[col].max()), 2),
                "median": round(float(sub[col].median()), 2),
            }

    # Model-agnostic permutation feature importance on held-out test split (normalized to sum to 1.0)
    rng = np.random.default_rng(42)
    base_acc = float(accuracy_score(y_test, y_pred_best))
    raw_imps = []
    for col in FEATURE_COLUMNS:
        drops = []
        for _ in range(30):
            X_perm = X_test.copy()
            X_perm[col] = rng.permutation(X_perm[col].values)
            perm_acc = float(accuracy_score(y_test, best_model.predict(X_perm)))
            drops.append(max(0.0, base_acc - perm_acc))
        raw_imps.append(float(np.mean(drops)))
    raw_imps_arr = np.array(raw_imps, dtype=float)
    if raw_imps_arr.sum() > 0:
        norm_imps = raw_imps_arr / raw_imps_arr.sum()
    else:
        coefs = np.abs(trained_models["Logistic Regression"].named_steps["clf"].coef_).mean(axis=0)
        norm_imps = coefs / coefs.sum()
    feature_importance = {
        col: round(float(imp), 4) for col, imp in zip(FEATURE_COLUMNS, norm_imps)
    }

    plots = save_plots(df, best_name, cm, comparisons)

    # Save trained artifact bundle
    artifact_bundle = {
        "pipeline": best_model,
        "model_name": best_name,
        "feature_columns": FEATURE_COLUMNS,
        "species_keys": SPECIES_KEYS,
        "species_stats": species_stats,
        "feature_importance": feature_importance,
    }
    joblib.dump(artifact_bundle, TABULAR_MODEL_PATH)

    metrics_payload = {
        "dataset": {
            "name": "Fisher's Iris Numerical Dataset",
            "total_records": int(len(df)),
            "train_records": int(len(X_train)),
            "test_records": int(len(X_test)),
            "features": FEATURE_COLUMNS,
            "classes": SPECIES_KEYS,
            "missing_values": int(df.isna().sum().sum()),
        },
        "selected_model": best_name,
        "test_accuracy": round(float(accuracy_score(y_test, y_pred_best)), 4),
        "test_precision_macro": round(float(precision_score(y_test, y_pred_best, average="macro")), 4),
        "test_recall_macro": round(float(recall_score(y_test, y_pred_best, average="macro")), 4),
        "test_f1_macro": round(float(f1_score(y_test, y_pred_best, average="macro")), 4),
        "confusion_matrix": cm.tolist(),
        "per_class_report": {
            sp: {
                "precision": round(float(report[sp]["precision"]), 4),
                "recall": round(float(report[sp]["recall"]), 4),
                "f1_score": round(float(report[sp]["f1-score"]), 4),
                "support": int(report[sp]["support"]),
            }
            for sp in SPECIES_KEYS
        },
        "model_comparisons": comparisons,
        "feature_importance": feature_importance,
        "species_stats": species_stats,
        "plots": plots,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(TABULAR_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"Best tabular model: {best_name}")
    print(f"Held-out test accuracy: {metrics_payload['test_accuracy']:.4f}")
    print(f"Saved model -> {TABULAR_MODEL_PATH}")
    print(f"Saved metrics -> {TABULAR_METRICS_PATH}")


if __name__ == "__main__":
    main()
