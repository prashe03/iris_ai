from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query

from app.services.dataset_service import (
    get_dataset_records,
    get_dataset_stats,
    get_species_educational_data,
)

router = APIRouter(prefix="/api", tags=["Dataset & Species"])


@router.get("/dataset")
def dataset_records(
    species: Optional[Literal["all", "setosa", "versicolor", "virginica"]] = Query(default="all"),
) -> dict:
    try:
        return get_dataset_records(species=species)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/dataset/stats")
def dataset_stats() -> dict:
    try:
        return get_dataset_stats()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/species")
def species_guide() -> dict:
    return {"species": get_species_educational_data()}
