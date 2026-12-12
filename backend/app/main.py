from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import GALLERY_IMAGES_DIR, PLOTS_DIR
from app.routes import dataset, model_info, predict
from app.services.image_model import image_service
from app.services.tabular_model import tabular_service


@asynccontextmanager
async def lifespan(_app: FastAPI):
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    GALLERY_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    # Warm-load trained models if artifacts exist
    try:
        tabular_service.load()
    except FileNotFoundError:
        pass
    try:
        image_service.load()
    except FileNotFoundError:
        pass
    yield


app = FastAPI(
    title="Iris AI – Intelligent Flower Classification API",
    description="Dual-pipeline ML/DL backend for Iris species classification using morphological measurements and flower images.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PLOTS_DIR.mkdir(parents=True, exist_ok=True)
GALLERY_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static/plots", StaticFiles(directory=str(PLOTS_DIR)), name="plots")
app.mount("/static/gallery", StaticFiles(directory=str(GALLERY_IMAGES_DIR)), name="gallery")

app.include_router(predict.router)
app.include_router(dataset.router)
app.include_router(model_info.router)


@app.get("/api/health", tags=["Health"])
def health_check() -> dict:
    return {
        "status": "ok",
        "tabular_model_loaded": tabular_service.is_loaded,
        "image_model_loaded": image_service.is_loaded,
    }
