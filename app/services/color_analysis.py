"""Supplementary flower colour analysis for both measurement and image workflows."""

from __future__ import annotations

import colorsys
from typing import Optional

import numpy as np
from PIL import Image

from app.config import SPECIES_INFO
from app.schemas import ColorAnalysisResult, DominantColorSwatch

# Typical petal hues observed across the three Iris species (note substantial overlap!)
SPECIES_TYPICAL_COLOURS = {
    "setosa": {"Purple", "Violet", "Blue", "White"},
    "versicolor": {"Purple", "Violet", "Blue", "White"},
    "virginica": {"Purple", "Violet", "Blue", "White"},
}


def analyze_user_colour(
    flower_colour: Optional[str],
    predicted_species_key: str,
) -> ColorAnalysisResult:
    display_name = SPECIES_INFO[predicted_species_key]["display_name"]
    if not flower_colour:
        return ColorAnalysisResult(
            selected_or_detected_colour=None,
            source="not_provided",
            is_supplementary_only=True,
            typical_for_predicted_species=None,
            explanation=(
                "No flower colour was provided. Because Iris setosa, Iris versicolor, and Iris virginica "
                "share overlapping purple, violet, and blue hues, morphological measurements remain the primary classifier."
            ),
        )

    typical_set = SPECIES_TYPICAL_COLOURS[predicted_species_key]
    is_typical = flower_colour in typical_set

    if flower_colour == "Yellow":
        explanation = (
            f"Yellow was selected as supplementary context. While {display_name} flowers typically display "
            f"violet, blue, or purple petals (with only a small yellow throat signal patch), rare cultivars or "
            f"other iris species (e.g. Iris pseudacorus) are solid yellow. Colour alone never overrides morphological features."
        )
    elif flower_colour == "White":
        explanation = (
            f"White is an occasional natural morph in {display_name} and its sister species. "
            f"Since white blooms occur across all three species, petal/sepal geometry drives the classification."
        )
    else:
        explanation = (
            f"{flower_colour} is a common hue for {display_name}, as well as for the other two Iris species. "
            f"Colour is treated strictly as supplementary context alongside the primary morphological features."
        )

    return ColorAnalysisResult(
        selected_or_detected_colour=flower_colour,
        source="user_selected",
        is_supplementary_only=True,
        typical_for_predicted_species=is_typical,
        explanation=explanation,
    )


def _classify_hsv_name(h: float, s: float, v: float) -> str:
    """Map normalized HSV (0..1) into botanical colour buckets."""
    if v > 0.78 and s < 0.18:
        return "White"
    if s < 0.16:
        return "Neutral / Foliage"
    deg = h * 360.0
    if 38 <= deg <= 68:
        return "Yellow"
    if 70 < deg <= 170:
        return "Green Foliage"
    if 170 < deg <= 245:
        return "Blue"
    if 245 < deg <= 275:
        return "Violet"
    if 275 < deg <= 325:
        return "Purple"
    return "Warm Accent"


def analyze_image_colour(image: Image.Image, predicted_species_key: str) -> ColorAnalysisResult:
    """Extract dominant floral HSV colour summary from the center/floral region of an uploaded photo."""
    resized = image.convert("RGB").resize((96, 96))
    arr = np.asarray(resized, dtype=np.float32) / 255.0

    # Weight center crop slightly more because flowers are typically framed centrally
    center = arr[16:80, 16:80].reshape(-1, 3)

    bucket_counts: dict[str, int] = {}
    bucket_rgbs: dict[str, list[np.ndarray]] = {}

    for r, g, b in center:
        h, s, v = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        label = _classify_hsv_name(h, s, v)
        if label in {"Green Foliage", "Neutral / Foliage"}:
            continue
        bucket_counts[label] = bucket_counts.get(label, 0) + 1
        bucket_rgbs.setdefault(label, []).append(np.array([r, g, b]))

    # Fallback if background/foliage dominated all buckets
    if not bucket_counts:
        for r, g, b in center:
            h, s, v = colorsys.rgb_to_hsv(float(r), float(g), float(b))
            label = _classify_hsv_name(h, s, v)
            bucket_counts[label] = bucket_counts.get(label, 0) + 1
            bucket_rgbs.setdefault(label, []).append(np.array([r, g, b]))

    total_floral_pixels = max(sum(bucket_counts.values()), 1)
    sorted_buckets = sorted(bucket_counts.items(), key=lambda kv: kv[1], reverse=True)

    swatches: list[DominantColorSwatch] = []
    for label, count in sorted_buckets[:4]:
        mean_rgb = np.mean(bucket_rgbs[label], axis=0)
        hex_code = "#{:02X}{:02X}{:02X}".format(
            int(np.clip(mean_rgb[0] * 255, 0, 255)),
            int(np.clip(mean_rgb[1] * 255, 0, 255)),
            int(np.clip(mean_rgb[2] * 255, 0, 255)),
        )
        swatches.append(
            DominantColorSwatch(
                hex=hex_code,
                label=label,
                percentage=round((count / total_floral_pixels) * 100.0, 1),
            )
        )

    floral_candidates = [b[0] for b in sorted_buckets if b[0] in {"Purple", "Blue", "Violet", "White", "Yellow"}]
    dominant_colour = floral_candidates[0] if floral_candidates else (sorted_buckets[0][0] if sorted_buckets else "Violet")

    display_name = SPECIES_INFO[predicted_species_key]["display_name"]
    typical = dominant_colour in SPECIES_TYPICAL_COLOURS[predicted_species_key]

    explanation = (
        f"Image colour analysis detected {dominant_colour} as the primary floral tone. "
        f"Because {display_name}, Iris versicolor, and Iris virginica all exhibit overlapping purple, violet, "
        f"and blue shades under varying lighting, colour is used only as supplementary context—petal/sepal shape "
        f"and spatial CNN features drive the prediction."
    )

    return ColorAnalysisResult(
        selected_or_detected_colour=dominant_colour,
        source="image_extracted",
        is_supplementary_only=True,
        typical_for_predicted_species=typical,
        explanation=explanation,
        dominant_palette=swatches,
    )
