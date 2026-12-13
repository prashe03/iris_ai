from __future__ import annotations

import math
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from app.config import FEATURE_BOUNDS, FLOWER_COLOURS


class MeasurementPredictionRequest(BaseModel):
    sepal_length: float = Field(..., description="Sepal length in centimeters")
    sepal_width: float = Field(..., description="Sepal width in centimeters")
    petal_length: float = Field(..., description="Petal length in centimeters")
    petal_width: float = Field(..., description="Petal width in centimeters")
    flower_colour: Optional[str] = Field(default=None, description="Optional flower colour hint")

    @field_validator("sepal_length", "sepal_width", "petal_length", "petal_width")
    @classmethod
    def check_finite_and_bounds(cls, v: float, info) -> float:
        if not math.isfinite(v):
            raise ValueError(f"{info.field_name} must be a finite number.")
        bounds = FEATURE_BOUNDS[info.field_name]
        if v < bounds["min"] or v > bounds["max"]:
            raise ValueError(
                f"{bounds['label']} must be between {bounds['min']} and {bounds['max']} {bounds['unit']}."
            )
        return round(float(v), 3)

    @field_validator("flower_colour")
    @classmethod
    def check_colour(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            return None
        matched = next((c for c in FLOWER_COLOURS if c.lower() == cleaned.lower()), None)
        if matched is None:
            raise ValueError(f"flower_colour must be one of: {', '.join(FLOWER_COLOURS)}.")
        return matched


class SpeciesProbability(BaseModel):
    species_key: Literal["setosa", "versicolor", "virginica"]
    display_name: str
    scientific_name: str
    probability: float


class FeatureContribution(BaseModel):
    feature: str
    label: str
    value: float
    predicted_species_mean: float
    predicted_species_range: str
    z_score: float
    importance_weight: float
    interpretation: str


class DominantColorSwatch(BaseModel):
    hex: str
    label: str
    percentage: float


class ColorAnalysisResult(BaseModel):
    selected_or_detected_colour: Optional[str]
    source: Literal["user_selected", "image_extracted", "not_provided"]
    is_supplementary_only: bool = True
    typical_for_predicted_species: Optional[bool] = None
    explanation: str
    dominant_palette: list[DominantColorSwatch] = Field(default_factory=list)


class MeasurementPredictionResponse(BaseModel):
    prediction_type: Literal["measurement"] = "measurement"
    predicted_species_key: Literal["setosa", "versicolor", "virginica"]
    predicted_species_name: str
    scientific_name: str
    confidence: float
    probabilities: list[SpeciesProbability]
    measurement_summary: dict[str, float]
    explanation_summary: str
    feature_contributions: list[FeatureContribution]
    color_analysis: ColorAnalysisResult
    model_name: str
    disclaimer: str


class VisualCharacteristic(BaseModel):
    title: str
    detail: str
    signal_strength: Literal["High", "Moderate", "Supporting"]


class ImagePredictionResponse(BaseModel):
    prediction_type: Literal["image"] = "image"
    predicted_species_key: Literal["setosa", "versicolor", "virginica"]
    predicted_species_name: str
    scientific_name: str
    confidence: float
    probabilities: list[SpeciesProbability]
    gradcam_overlay_base64: str
    visual_characteristics: list[VisualCharacteristic]
    explanation_summary: str
    color_analysis: ColorAnalysisResult
    model_name: str
    image_dimensions: dict[str, int]
    disclaimer: str
