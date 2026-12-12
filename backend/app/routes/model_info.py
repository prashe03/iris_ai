from __future__ import annotations

from fastapi import APIRouter

from app.services.dataset_service import get_all_model_metrics

router = APIRouter(prefix="/api/models", tags=["Model Information"])


@router.get("/metrics")
def model_metrics() -> dict:
    return get_all_model_metrics()
