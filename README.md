# Iris AI – Intelligent Flower Classification System

Iris AI classifies *Iris setosa*, *Iris versicolor*, and *Iris virginica* using two independent machine learning pipelines paired with a React + TypeScript + Tailwind CSS web interface and a FastAPI backend.

## Intern ID : CIS753

## Features

- **Measurement-Based Classification (Scikit-learn)**: Validates sepal length/width and petal length/width (cm), predicts species probabilities using a calibrated Linear Discriminant Analysis pipeline trained on Fisher's 150-record dataset, and explains per-feature contributions alongside optional supplementary flower colour analysis.
- **Image-Based Classification (PyTorch ResNet18 + Grad-CAM)**: Analyzes uploaded JPG, JPEG, or PNG iris photographs using a transfer-learned ResNet18 model trained on a separate 450-photo research-grade iNaturalist dataset, returning species probabilities, Grad-CAM spatial attention overlays, detected visual cues, and dominant floral HSV colour swatches.
- **Explore Flowers**: Botanical reference guide featuring real iNaturalist photographs, morphology notes (sepals vs. petals), measurement ranges, and identification cues for all three species.

## Tech Stack

- **Frontend**: React 19, TypeScript, Vite 6, Tailwind CSS v4, Lucide React
- **Backend**: Python, FastAPI, Pydantic, Uvicorn
- **Machine Learning**: Scikit-learn, PyTorch, Torchvision, Pandas, NumPy, Matplotlib, Pillow

## Local Setup

### 1. Backend (FastAPI + ML)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

*(Optional — re-download raw training images & retrain models)*:

```powershell
.\backend\.venv\Scripts\python.exe backend\ml\download_images.py
.\backend\.venv\Scripts\python.exe backend\ml\train_tabular.py
.\backend\.venv\Scripts\python.exe backend\ml\train_image.py
```

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

*(Note: `frontend/vite.config.ts` proxies `/api` and `/static` requests to `http://127.0.0.1:8010`.)*

### 3. Tests

```powershell
.\backend\.venv\Scripts\python.exe -m pytest backend\tests\test_api.py -v
cd frontend; npm run build
```
