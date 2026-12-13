import React, { useState } from "react";
import { AlertTriangle, Loader2, Palette, Ruler, Sparkles } from "lucide-react";
import type { FlowerColour, MeasurementPredictionResponse } from "../types/iris";
import { predictByMeasurements } from "../services/api";

const FIELD_META = [
  {
    key: "sepal_length",
    label: "Sepal Length (cm)",
    min: 2.0,
    max: 12.0,
    step: 0.1,
  },
  {
    key: "sepal_width",
    label: "Sepal Width (cm)",
    min: 1.0,
    max: 8.0,
    step: 0.1,
  },
  {
    key: "petal_length",
    label: "Petal Length (cm)",
    min: 0.2,
    max: 10.0,
    step: 0.1,
  },
  {
    key: "petal_width",
    label: "Petal Width (cm)",
    min: 0.05,
    max: 5.0,
    step: 0.1,
  },
] as const;

const COLOURS: Array<{ value: FlowerColour | ""; label: string; dot: string }> = [
  { value: "", label: "Not specified", dot: "bg-slate-300" },
  { value: "Purple", label: "Purple", dot: "bg-purple-600" },
  { value: "Blue", label: "Blue", dot: "bg-blue-600" },
  { value: "Violet", label: "Violet", dot: "bg-violet-600" },
  { value: "White", label: "White", dot: "bg-white border border-slate-300" },
  { value: "Yellow", label: "Yellow", dot: "bg-yellow-400" },
];

export function MeasurementForm({
  onPredicted,
}: {
  onPredicted: (result: MeasurementPredictionResponse) => void;
}) {
  const [inputs, setInputs] = useState({
    sepal_length: "5.1",
    sepal_width: "3.5",
    petal_length: "1.4",
    petal_width: "0.2",
  });
  const [flowerColour, setFlowerColour] = useState<FlowerColour | "">("");
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [apiError, setApiError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const validateAll = (): boolean => {
    const errors: Record<string, string> = {};
    for (const field of FIELD_META) {
      const raw = inputs[field.key].trim();
      if (!raw) {
        errors[field.key] = `${field.label} is required.`;
        continue;
      }
      const num = Number(raw);
      if (!Number.isFinite(num)) {
        errors[field.key] = "Please enter a valid number.";
        continue;
      }
      if (num < field.min || num > field.max) {
        errors[field.key] = `Must be between ${field.min} and ${field.max} cm.`;
      }
    }
    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setApiError(null);
    if (!validateAll()) return;

    setLoading(true);
    try {
      const res = await predictByMeasurements({
        sepal_length: Number(inputs.sepal_length),
        sepal_width: Number(inputs.sepal_width),
        petal_length: Number(inputs.petal_length),
        petal_width: Number(inputs.petal_width),
        flower_colour: flowerColour,
      });
      onPredicted(res);
    } catch (err) {
      setApiError(err instanceof Error ? err.message : "Failed to run measurement prediction.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} noValidate className="space-y-6">
      <div className="flex items-center gap-2 text-sm font-semibold text-violet-950">
        <Ruler className="w-4 h-4 text-violet-600" />
        <span>Botanical Measurements (cm)</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {FIELD_META.map((field) => {
          const err = fieldErrors[field.key];
          return (
            <div key={field.key} className="space-y-1.5">
              <label
                htmlFor={field.key}
                className="block text-sm font-medium text-slate-700"
              >
                {field.label}
              </label>
              <input
                id={field.key}
                name={field.key}
                type="number"
                step={field.step}
                min={field.min}
                max={field.max}
                value={inputs[field.key]}
                onChange={(e) => {
                  setInputs((prev) => ({ ...prev, [field.key]: e.target.value }));
                  if (fieldErrors[field.key]) {
                    setFieldErrors((prev) => {
                      const copy = { ...prev };
                      delete copy[field.key];
                      return copy;
                    });
                  }
                }}
                className={`w-full px-3.5 py-2.5 rounded-xl border font-mono text-sm bg-white focus:outline-none focus:ring-2 transition-all ${
                  err
                    ? "border-rose-400 focus:ring-rose-200"
                    : "border-violet-200 focus:border-violet-500 focus:ring-violet-200"
                }`}
              />
              {err && <p className="text-xs text-rose-600 font-medium">{err}</p>}
            </div>
          );
        })}
      </div>

      <div className="p-4 rounded-2xl bg-violet-50/60 border border-violet-200/70 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-sm font-semibold text-violet-950">
            <Palette className="w-4 h-4 text-violet-600" />
            <span>Flower Colour (Optional Supplementary Context)</span>
          </div>
          <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-white text-violet-700 border border-violet-200">
            Advisory only
          </span>
        </div>
        <p className="text-xs text-slate-600">
          Iris species share overlapping purple, blue, and violet shades, so colour is used only as
          supporting botanical context—never as the sole predictor.
        </p>
        <div className="flex flex-wrap gap-2">
          {COLOURS.map((col) => {
            const active = flowerColour === col.value;
            return (
              <button
                key={col.label}
                type="button"
                onClick={() => setFlowerColour(col.value)}
                className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs font-medium border transition-all cursor-pointer ${
                  active
                    ? "bg-violet-600 text-white border-violet-600 shadow-sm"
                    : "bg-white text-slate-700 border-violet-200 hover:border-violet-400"
                }`}
              >
                <span className={`w-2.5 h-2.5 rounded-full ${col.dot}`} />
                {col.label}
              </button>
            );
          })}
        </div>
      </div>

      {apiError && (
        <div className="flex items-start gap-2.5 p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-sm text-rose-800">
          <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
          <span>{apiError}</span>
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-700 hover:to-indigo-700 text-white font-semibold text-sm shadow-md shadow-violet-200 disabled:opacity-60 transition-all cursor-pointer"
      >
        {loading ? (
          <>
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Running Scikit-learn Classifier...</span>
          </>
        ) : (
          <>
            <Sparkles className="w-4 h-4" />
            <span>Predict Species</span>
          </>
        )}
      </button>
    </form>
  );
}
