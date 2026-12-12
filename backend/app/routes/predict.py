from __future__ import annotations

import io
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.schemas import (
    ImagePredictionResponse,
    MeasurementPredictionRequest,
    MeasurementPredictionResponse,
)
from app.services.image_model import image_service
from app.services.tabular_model import tabular_service

router = APIRouter(prefix="/api/predict", tags=["Prediction"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_FORMATS = {"JPEG", "PNG"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post("/measurements", response_model=MeasurementPredictionResponse)
def predict_from_measurements(payload: MeasurementPredictionRequest) -> MeasurementPredictionResponse:
    try:
        return tabular_service.predict(payload)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Measurement prediction failed: {exc}") from exc


@router.post("/image", response_model=ImagePredictionResponse)
async def predict_from_image(file: UploadFile = File(...)) -> ImagePredictionResponse:
    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext and ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file extension. Please upload a JPG, JPEG, or PNG image.",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds the 10 MB upload limit.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img_format = (img.format or "").upper()
            if img_format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid image format. Only JPG, JPEG, and PNG images are supported.",
                )
            rgb_img = img.convert("RGB")
            if rgb_img.width < 32 or rgb_img.height < 32:
                raise HTTPException(
                    status_code=400,
                    detail="Image resolution is too small (minimum 32x32 pixels).",
                )
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not decode uploaded file as a valid JPG or PNG image.",
        ) from exc

    try:
        return image_service.predict(rgb_img)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Image prediction failed: {exc}") from exc
