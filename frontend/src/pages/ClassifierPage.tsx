import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Camera, Ruler, Sparkles } from "lucide-react";
import { ImageUploadPanel } from "../components/ImageUploadPanel";
import { MeasurementForm } from "../components/MeasurementForm";
import { PredictionResultsSection } from "../components/PredictionResultsSection";
import { usePredictionStore } from "../context/PredictionContext";

export function ClassifierPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialMode = searchParams.get("mode") === "image" ? "image" : "measurement";
  const [mode, setMode] = useState<"measurement" | "image">(initialMode);
  const { recordPrediction } = usePredictionStore();
  const resultsRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const paramMode = searchParams.get("mode");
    if (paramMode === "image" || paramMode === "measurement") {
      setMode(paramMode);
    }
  }, [searchParams]);

  const switchMode = (next: "measurement" | "image") => {
    setMode(next);
    setSearchParams({ mode: next });
  };

  const scrollToResults = () => {
    requestAnimationFrame(() => {
      resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  };

  return (
    <div className="space-y-8 animate-fade-up">
      <div>
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-violet-100 text-violet-800 text-xs font-semibold mb-2">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Dual-Mode AI Classification</span>
        </div>
        <h1 className="font-serif text-3xl sm:text-4xl font-bold text-slate-900">
          AI Iris Classifier
        </h1>
        <p className="text-sm sm:text-base text-slate-600 mt-1 max-w-2xl">
          Classify an iris specimen using exact flower measurements or by uploading a real flower
          photograph. Results appear below with calibrated confidence, all three species
          probabilities, and model explanations.
        </p>
      </div>

      {/* Mode Selector */}
      <div className="inline-flex p-1.5 rounded-2xl bg-violet-100/80 border border-violet-200/80">
        <button
          type="button"
          onClick={() => switchMode("measurement")}
          className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all cursor-pointer ${
            mode === "measurement"
              ? "bg-white text-violet-900 shadow-sm"
              : "text-slate-600 hover:text-violet-900"
          }`}
        >
          <Ruler className="w-4 h-4 text-violet-600" />
          <span>Measurement-Based</span>
        </button>
        <button
          type="button"
          onClick={() => switchMode("image")}
          className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all cursor-pointer ${
            mode === "image"
              ? "bg-white text-blue-900 shadow-sm"
              : "text-slate-600 hover:text-blue-900"
          }`}
        >
          <Camera className="w-4 h-4 text-blue-600" />
          <span>Image-Based</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-8 glass-card rounded-3xl p-6 sm:p-8">
          {mode === "measurement" ? (
            <MeasurementForm
              onPredicted={(result) => {
                recordPrediction(result);
                scrollToResults();
              }}
            />
          ) : (
            <ImageUploadPanel
              onPredicted={(result, previewUrl) => {
                recordPrediction(result, previewUrl);
                scrollToResults();
              }}
            />
          )}
        </div>

        <aside className="lg:col-span-4 space-y-4">
          <div className="glass-card rounded-2xl p-5 space-y-3">
            <h2 className="font-semibold text-slate-900 text-sm">
              {mode === "measurement" ? "How to Measure an Iris" : "Tips for Accurate Photo Prediction"}
            </h2>
            {mode === "measurement" ? (
              <ul className="space-y-2.5 text-xs text-slate-600 leading-relaxed">
                <li>
                  <strong className="text-violet-900">Sepals (Falls):</strong> The three outer,
                  drooping floral segments that often display a yellow or white throat signal.
                </li>
                <li>
                  <strong className="text-violet-900">Petals (Standards):</strong> The three inner,
                  upright segments. Noticeably tiny (1.0–1.9 cm) in <em>Iris setosa</em>.
                </li>
                <li>
                  <strong className="text-violet-900">Flower Colour:</strong> Treated strictly as
                  supplementary information because all three species share overlapping violet/blue shades.
                </li>
              </ul>
            ) : (
              <ul className="space-y-2.5 text-xs text-slate-600 leading-relaxed">
                <li>
                  <strong className="text-blue-900">Framing:</strong> Center a single open bloom so
                  both upright petals and spreading sepals are visible.
                </li>
                <li>
                  <strong className="text-blue-900">Separate Image Dataset:</strong> This ResNet18
                  model was trained on real iNaturalist photos, completely separate from Fisher&apos;s
                  150-row tabular CSV.
                </li>
                <li>
                  <strong className="text-blue-900">Grad-CAM Inspection:</strong> In the results
                  below, verify whether the heatmap highlights the flower rather than background leaves.
                </li>
              </ul>
            )}
          </div>
        </aside>
      </div>

      <div ref={resultsRef}>
        <PredictionResultsSection />
      </div>
    </div>
  );
}
