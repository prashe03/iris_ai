"""Inference and local explanation service for the Scikit-learn tabular Iris classifier."""

from __future__ import annotations

from typing import Optional

import joblib
import numpy as np
import pandas as pd

from app.config import (
    CONFIDENCE_DISCLAIMER,
    FEATURE_BOUNDS,
    SPECIES_INFO,
    SPECIES_KEYS,
    TABULAR_MODEL_PATH,
)
from app.schemas import (
    FeatureContribution,
    MeasurementPredictionRequest,
    MeasurementPredictionResponse,
    SpeciesProbability,
)
from app.services.color_analysis import analyze_user_colour


class TabularModelService:
    def __init__(self) -> None:
        self._bundle: Optional[dict] = None

    def load(self) -> None:
        if not TABULAR_MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Tabular model artifact missing at {TABULAR_MODEL_PATH}. Run ml/train_tabular.py."
            )
        self._bundle = joblib.load(TABULAR_MODEL_PATH)

    @property
    def is_loaded(self) -> bool:
        return self._bundle is not None

    def predict(self, payload: MeasurementPredictionRequest) -> MeasurementPredictionResponse:
        if self._bundle is None:
            self.load()
        assert self._bundle is not None

        pipeline = self._bundle["pipeline"]
        feature_columns = self._bundle["feature_columns"]
        species_stats = self._bundle["species_stats"]
        feature_importance = self._bundle["feature_importance"]
        model_name = self._bundle["model_name"]

        row = {
            "sepal_length": payload.sepal_length,
            "sepal_width": payload.sepal_width,
            "petal_length": payload.petal_length,
            "petal_width": payload.petal_width,
        }
        df_input = pd.DataFrame([row], columns=feature_columns)

        probs = pipeline.predict_proba(df_input)[0]
        pred_idx = int(np.argmax(probs))
        pred_key = SPECIES_KEYS[pred_idx]
        pred_info = SPECIES_INFO[pred_key]
        confidence = float(probs[pred_idx])

        prob_list = [
            SpeciesProbability(
                species_key=sp,
                display_name=SPECIES_INFO[sp]["display_name"],
                scientific_name=SPECIES_INFO[sp]["scientific_name"],
                probability=round(float(probs[i]), 4),
            )
            for i, sp in enumerate(SPECIES_KEYS)
        ]
        prob_list.sort(key=lambda item: item.probability, reverse=True)

        # Build transparent per-feature explanations comparing against predicted species & others
        contributions: list[FeatureContribution] = []
        strongest_aligns: list[str] = []

        for col in feature_columns:
            val = row[col]
            sp_stat = species_stats[pred_key][col]
            mean = sp_stat["mean"]
            std = max(sp_stat["std"], 1e-3)
            z = (val - mean) / std
            sp_min, sp_max = sp_stat["min"], sp_stat["max"]
            imp = float(feature_importance.get(col, 0.25))

            if sp_min <= val <= sp_max:
                if abs(z) <= 0.75:
                    interp = (
                        f"Closely matches {pred_info['display_name']} (mean {mean:.2f} cm, "
                        f"typical range {sp_min:.1f}–{sp_max:.1f} cm)."
                    )
                    strongest_aligns.append(f"{FEATURE_BOUNDS[col]['label'].replace(' (cm)', '')} ({val:.2f} cm)")
                else:
                    interp = (
                        f"Falls within {pred_info['display_name']}'s observed range "
                        f"({sp_min:.1f}–{sp_max:.1f} cm), slightly {'above' if z > 0 else 'below'} its mean ({mean:.2f} cm)."
                    )
            else:
                direction = "above" if val > sp_max else "below"
                interp = (
                    f"Outside {pred_info['display_name']}'s training range ({sp_min:.1f}–{sp_max:.1f} cm; "
                    f"{direction} observed max/min), which introduces predictive uncertainty."
                )

            contributions.append(
                FeatureContribution(
                    feature=col,
                    label=FEATURE_BOUNDS[col]["label"],
                    value=val,
                    predicted_species_mean=round(mean, 2),
                    predicted_species_range=f"{sp_min:.1f}–{sp_max:.1f} cm",
                    z_score=round(float(z), 2),
                    importance_weight=round(imp, 3),
                    interpretation=interp,
                )
            )

        contributions.sort(key=lambda c: c.importance_weight, reverse=True)

        runner_up = prob_list[1]
        margin = confidence - runner_up.probability
        if pred_key == "setosa" and payload.petal_length < 2.2:
            key_reason = (
                f"Compact petal dimensions (petal length {payload.petal_length:.2f} cm, petal width "
                f"{payload.petal_width:.2f} cm) strongly separate Iris Setosa from Iris Versicolor and Iris Virginica."
            )
        elif strongest_aligns:
            key_reason = (
                f"The {model_name} classifier assigned {confidence * 100:.1f}% probability to {pred_info['display_name']} "
                f"(margin +{margin * 100:.1f}% over {runner_up.display_name}), driven primarily by "
                f"{', '.join(strongest_aligns[:2])}."
            )
        else:
            key_reason = (
                f"The {model_name} classifier selected {pred_info['display_name']} as the closest statistical match "
                f"({confidence * 100:.1f}% probability vs {runner_up.probability * 100:.1f}% for {runner_up.display_name}), "
                f"though one or more inputs lie near or outside typical training bounds."
            )

        color_analysis = analyze_user_colour(payload.flower_colour, pred_key)

        return MeasurementPredictionResponse(
            predicted_species_key=pred_key,
            predicted_species_name=pred_info["display_name"],
            scientific_name=pred_info["scientific_name"],
            confidence=round(confidence, 4),
            probabilities=prob_list,
            measurement_summary=row,
            explanation_summary=key_reason,
            feature_contributions=contributions,
            color_analysis=color_analysis,
            model_name=model_name,
            disclaimer=CONFIDENCE_DISCLAIMER,
        )


tabular_service = TabularModelService()
