from __future__ import annotations

import io
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import GALLERY_IMAGES_DIR
from app.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["tabular_model_loaded"] is True
        assert data["image_model_loaded"] is True


def test_measurement_prediction_setosa_and_colour():
    with TestClient(app) as client:
        resp = client.post(
            "/api/predict/measurements",
            json={
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2,
                "flower_colour": "Violet",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["predicted_species_key"] == "setosa"
        assert data["confidence"] > 0.85
        assert len(data["probabilities"]) == 3
        assert abs(sum(p["probability"] for p in data["probabilities"]) - 1.0) < 0.02
        assert data["color_analysis"]["is_supplementary_only"] is True
        assert data["color_analysis"]["selected_or_detected_colour"] == "Violet"
        assert len(data["feature_contributions"]) == 4


def test_measurement_validation_rejects_out_of_bounds():
    with TestClient(app) as client:
        resp = client.post(
            "/api/predict/measurements",
            json={
                "sepal_length": -2.0,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2,
            },
        )
        assert resp.status_code == 422


def test_image_prediction_with_real_gallery_photo():
    sample_photos = list(GALLERY_IMAGES_DIR.glob("*/*.jpg"))
    assert sample_photos, "Expected gallery images to exist for image prediction test."
    with TestClient(app) as client:
        with open(sample_photos[0], "rb") as f:
            resp = client.post(
                "/api/predict/image",
                files={"file": (sample_photos[0].name, f, "image/jpeg")},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["predicted_species_key"] in {"setosa", "versicolor", "virginica"}
        assert len(data["probabilities"]) == 3
        assert abs(sum(p["probability"] for p in data["probabilities"]) - 1.0) < 0.02
        assert data["gradcam_overlay_base64"].startswith("data:image/png;base64,")
        assert len(data["visual_characteristics"]) >= 3
        assert data["color_analysis"]["is_supplementary_only"] is True


def test_image_prediction_rejects_non_image():
    with TestClient(app) as client:
        resp = client.post(
            "/api/predict/image",
            files={"file": ("not_an_image.txt", b"hello world", "text/plain")},
        )
        assert resp.status_code == 400


def test_image_prediction_rejects_tiny_image():
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), color=(120, 80, 200)).save(buf, format="PNG")
    buf.seek(0)
    with TestClient(app) as client:
        resp = client.post(
            "/api/predict/image",
            files={"file": ("tiny.png", buf, "image/png")},
        )
        assert resp.status_code == 400


def test_dataset_and_metrics_endpoints():
    with TestClient(app) as client:
        r_data = client.get("/api/dataset")
        assert r_data.status_code == 200
        assert r_data.json()["total_records"] == 150

        r_filtered = client.get("/api/dataset?species=setosa")
        assert r_filtered.status_code == 200
        assert r_filtered.json()["total_records"] == 50

        r_stats = client.get("/api/dataset/stats")
        assert r_stats.status_code == 200
        assert r_stats.json()["overview"]["total_records"] == 150

        r_species = client.get("/api/species")
        assert r_species.status_code == 200
        assert len(r_species.json()["species"]) == 3

        r_metrics = client.get("/api/models/metrics")
        assert r_metrics.status_code == 200
        metrics = r_metrics.json()
        assert metrics["tabular"]["test_accuracy"] > 0.85
        assert metrics["image"]["test_accuracy"] > 0.50
