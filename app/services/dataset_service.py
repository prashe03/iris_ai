"""Dataset explorer and model metrics service."""

from __future__ import annotations

import json
from typing import Optional

import numpy as np
import pandas as pd

from app.config import (
    GALLERY_MANIFEST_PATH,
    IMAGE_METRICS_PATH,
    SPECIES_INFO,
    SPECIES_KEYS,
    TABULAR_CSV_PATH,
    TABULAR_METRICS_PATH,
)

FEATURE_LABELS = {
    "sepal_length": "Sepal Length (cm)",
    "sepal_width": "Sepal Width (cm)",
    "petal_length": "Petal Length (cm)",
    "petal_width": "Petal Width (cm)",
}


def load_tabular_df() -> pd.DataFrame:
    if not TABULAR_CSV_PATH.exists():
        raise FileNotFoundError(f"Missing tabular CSV at {TABULAR_CSV_PATH}.")
    return pd.read_csv(TABULAR_CSV_PATH)


def get_dataset_records(species: Optional[str] = None) -> dict:
    df = load_tabular_df()
    if species and species != "all":
        df = df[df["species"] == species]

    records = [
        {
            "id": int(idx) + 1,
            "sepal_length": float(row["sepal_length"]),
            "sepal_width": float(row["sepal_width"]),
            "petal_length": float(row["petal_length"]),
            "petal_width": float(row["petal_width"]),
            "species": row["species"],
            "display_name": SPECIES_INFO[row["species"]]["display_name"],
        }
        for idx, row in df.iterrows()
    ]

    return {
        "total_records": int(len(records)),
        "features": list(FEATURE_LABELS.keys()),
        "records": records,
    }


def get_dataset_stats() -> dict:
    df = load_tabular_df()
    features = list(FEATURE_LABELS.keys())

    # 1. Per-feature binned distributions broken down by species (8 bins per feature)
    distributions = {}
    for feat in features:
        vals = df[feat].values
        counts, bin_edges = np.histogram(vals, bins=8)
        bins_payload = []
        for i in range(len(counts)):
            lo, hi = float(bin_edges[i]), float(bin_edges[i + 1])
            label = f"{lo:.1f}–{hi:.1f}"
            entry = {"range": label, "min": round(lo, 2), "max": round(hi, 2)}
            for sp in SPECIES_KEYS:
                sp_vals = df[df["species"] == sp][feat].values
                if i == len(counts) - 1:
                    c = int(((sp_vals >= lo) & (sp_vals <= hi)).sum())
                else:
                    c = int(((sp_vals >= lo) & (sp_vals < hi)).sum())
                entry[sp] = c
            bins_payload.append(entry)
        distributions[feat] = bins_payload

    # 2. Per-species summary stats (mean, min, max, std)
    species_summary = []
    for sp in SPECIES_KEYS:
        sub = df[df["species"] == sp]
        item = {
            "species": sp,
            "display_name": SPECIES_INFO[sp]["display_name"],
            "scientific_name": SPECIES_INFO[sp]["scientific_name"],
            "count": int(len(sub)),
        }
        for feat in features:
            item[feat] = {
                "mean": round(float(sub[feat].mean()), 2),
                "std": round(float(sub[feat].std(ddof=1)), 2),
                "min": round(float(sub[feat].min()), 2),
                "max": round(float(sub[feat].max()), 2),
            }
        species_summary.append(item)

    # 3. Overall feature means by species for grouped bar chart
    comparison_by_feature = []
    for feat in features:
        row = {"feature": feat, "label": FEATURE_LABELS[feat]}
        for sp in SPECIES_KEYS:
            row[sp] = round(float(df[df["species"] == sp][feat].mean()), 2)
        comparison_by_feature.append(row)

    image_dataset_summary = None
    if IMAGE_METRICS_PATH.exists():
        with open(IMAGE_METRICS_PATH, "r", encoding="utf-8") as f:
            image_dataset_summary = json.load(f).get("dataset")

    return {
        "overview": {
            "total_records": int(len(df)),
            "num_features": len(features),
            "num_classes": len(SPECIES_KEYS),
            "missing_values": int(df.isna().sum().sum()),
            "class_balance": {sp: int((df["species"] == sp).sum()) for sp in SPECIES_KEYS},
        },
        "distributions": distributions,
        "species_summary": species_summary,
        "comparison_by_feature": comparison_by_feature,
        "image_dataset_summary": image_dataset_summary,
    }


def get_species_educational_data() -> list[dict]:
    gallery = {}
    if GALLERY_MANIFEST_PATH.exists():
        with open(GALLERY_MANIFEST_PATH, "r", encoding="utf-8") as f:
            gallery = json.load(f)

    tabular_stats = {}
    if TABULAR_METRICS_PATH.exists():
        with open(TABULAR_METRICS_PATH, "r", encoding="utf-8") as f:
            tabular_stats = json.load(f).get("species_stats", {})

    result = []
    for sp in SPECIES_KEYS:
        info = dict(SPECIES_INFO[sp])
        info["photos"] = gallery.get(sp, [])
        info["measurement_ranges"] = tabular_stats.get(sp, {})
        result.append(info)
    return result


def get_all_model_metrics() -> dict:
    tabular = None
    image = None
    if TABULAR_METRICS_PATH.exists():
        with open(TABULAR_METRICS_PATH, "r", encoding="utf-8") as f:
            tabular = json.load(f)
    if IMAGE_METRICS_PATH.exists():
        with open(IMAGE_METRICS_PATH, "r", encoding="utf-8") as f:
            image = json.load(f)
    return {
        "tabular": tabular,
        "image": image,
    }
