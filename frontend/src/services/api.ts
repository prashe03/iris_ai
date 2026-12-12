import type {
  DatasetRecord,
  DatasetStatsResponse,
  FlowerColour,
  ImagePredictionResponse,
  MeasurementPredictionResponse,
  ModelMetricsResponse,
  SpeciesEducationalItem,
} from "../types/iris";

async function parseErrorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") {
      return body.detail;
    }
    if (Array.isArray(body?.detail) && body.detail.length > 0) {
      return body.detail
        .map((err: { msg?: string }) => err.msg || "Invalid input value")
        .join(" ");
    }
  } catch {
    // fallback below
  }
  return `Request failed (${response.status} ${response.statusText})`;
}

export async function predictByMeasurements(payload: {
  sepal_length: number;
  sepal_width: number;
  petal_length: number;
  petal_width: number;
  flower_colour?: FlowerColour | "";
}): Promise<MeasurementPredictionResponse> {
  const res = await fetch("/api/predict/measurements", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      sepal_length: payload.sepal_length,
      sepal_width: payload.sepal_width,
      petal_length: payload.petal_length,
      petal_width: payload.petal_width,
      flower_colour: payload.flower_colour || null,
    }),
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return res.json();
}

export async function predictByImage(file: File): Promise<ImagePredictionResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch("/api/predict/image", {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return res.json();
}

export async function fetchDatasetRecords(
  species: "all" | "setosa" | "versicolor" | "virginica" = "all"
): Promise<{ total_records: number; features: string[]; records: DatasetRecord[] }> {
  const res = await fetch(`/api/dataset?species=${encodeURIComponent(species)}`);
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return res.json();
}

export async function fetchDatasetStats(): Promise<DatasetStatsResponse> {
  const res = await fetch("/api/dataset/stats");
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return res.json();
}

export async function fetchSpeciesGuide(): Promise<{ species: SpeciesEducationalItem[] }> {
  const res = await fetch("/api/species");
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return res.json();
}

export async function fetchModelMetrics(): Promise<ModelMetricsResponse> {
  const res = await fetch("/api/models/metrics");
  if (!res.ok) {
    throw new Error(await parseErrorMessage(res));
  }
  return res.json();
}
