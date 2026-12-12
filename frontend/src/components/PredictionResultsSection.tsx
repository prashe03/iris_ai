import { useState } from "react";
import {
  Camera,
  Eye,
  History,
  Palette,
  Ruler,
  Trash2,
} from "lucide-react";
import { ConfidenceMeter } from "./ConfidenceMeter";
import { usePredictionStore } from "../context/PredictionContext";

export function PredictionResultsSection() {
  const { latestPrediction, history, selectPrediction, clearHistory } = usePredictionStore();
  const [showGradCam, setShowGradCam] = useState(true);

  if (!latestPrediction) {
    return null;
  }

  const { result, previewImageUrl, timestamp } = latestPrediction;
  const isMeasurement = result.prediction_type === "measurement";

  return (
    <section className="space-y-6 pt-4 border-t border-violet-200/70 animate-fade-up">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900">
            Classification Results
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Mode: {isMeasurement ? "Measurement-Based ML" : "Image-Based CNN"} · Evaluated at {timestamp}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-8 space-y-6">
          <div className="glass-card rounded-3xl p-6 sm:p-8">
            <ConfidenceMeter
              predictedKey={result.predicted_species_key}
              predictedName={result.predicted_species_name}
              scientificName={result.scientific_name}
              confidence={result.confidence}
              probabilities={result.probabilities}
              modelName={result.model_name}
              disclaimer={result.disclaimer}
            />
          </div>

          {/* Model Explanation */}
          <div className="glass-card rounded-3xl p-6 sm:p-8 space-y-5">
            <h3 className="font-serif text-xl font-bold text-slate-900">
              Why the Model Predicted {result.predicted_species_name}
            </h3>
            <p className="text-sm text-slate-700 leading-relaxed bg-violet-50/70 border border-violet-200/70 rounded-2xl p-4">
              {result.explanation_summary}
            </p>

            {result.prediction_type === "measurement" ? (
              <div className="space-y-4">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Measurement Summary &amp; Feature Breakdown
                </h4>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  {Object.entries(result.measurement_summary).map(([key, val]) => (
                    <div
                      key={key}
                      className="p-3.5 rounded-2xl bg-white border border-violet-100 text-center"
                    >
                      <div className="text-[11px] font-medium text-slate-500 capitalize">
                        {key.replace("_", " ")}
                      </div>
                      <div className="font-mono text-xl font-bold text-violet-800 mt-0.5">
                        {val.toFixed(2)}{" "}
                        <span className="text-xs font-normal text-slate-400">cm</span>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="space-y-2.5">
                  {result.feature_contributions.map((fc) => (
                    <div
                      key={fc.feature}
                      className="p-4 rounded-2xl bg-white border border-slate-200/80 space-y-1.5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-sm font-semibold text-slate-900">{fc.label}</span>
                        <div className="flex items-center gap-2 text-xs font-mono">
                          <span className="px-2 py-0.5 rounded-md bg-violet-100 text-violet-800 font-semibold">
                            Input: {fc.value.toFixed(2)} cm
                          </span>
                          <span className="text-slate-500">
                            Species Range: {fc.predicted_species_range}
                          </span>
                          <span className="text-slate-400">
                            z={fc.z_score >= 0 ? `+${fc.z_score}` : fc.z_score}
                          </span>
                        </div>
                      </div>
                      <p className="text-xs text-slate-600">{fc.interpretation}</p>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-5">
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Uploaded Flower &amp; Visual Attention Map
                    </h4>
                    <button
                      type="button"
                      onClick={() => setShowGradCam((prev) => !prev)}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-violet-100 text-violet-800 hover:bg-violet-200 cursor-pointer"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      <span>{showGradCam ? "Showing Grad-CAM + Original" : "Show Grad-CAM"}</span>
                    </button>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    {previewImageUrl && (
                      <div className="rounded-2xl border border-slate-200 bg-white p-3 space-y-2">
                        <div className="text-xs font-semibold text-slate-700">Uploaded Image</div>
                        <img
                          src={previewImageUrl}
                          alt="Uploaded flower"
                          className="w-full h-56 object-contain rounded-xl bg-slate-50"
                        />
                        <div className="text-[11px] text-slate-400 font-mono">
                          Original: {result.image_dimensions.width} ×{" "}
                          {result.image_dimensions.height} px
                        </div>
                      </div>
                    )}

                    {showGradCam && (
                      <div className="rounded-2xl border border-violet-200 bg-violet-50/40 p-3 space-y-2">
                        <div className="text-xs font-semibold text-violet-900">
                          Grad-CAM Spatial Attention
                        </div>
                        <img
                          src={result.gradcam_overlay_base64}
                          alt="Grad-CAM visual attention heatmap"
                          className="w-full h-56 object-contain rounded-xl bg-slate-900/5"
                        />
                        <div className="text-[11px] text-violet-700">
                          Brighter warm regions indicate pixels with highest gradient impact on{" "}
                          {result.predicted_species_name}.
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                <div className="space-y-2.5">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Important Visual Characteristics Detected
                  </h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {result.visual_characteristics.map((vc) => (
                      <div
                        key={vc.title}
                        className="p-4 rounded-2xl bg-white border border-slate-200/80 space-y-1.5"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-sm font-semibold text-slate-900">{vc.title}</span>
                          <span
                            className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                              vc.signal_strength === "High"
                                ? "bg-violet-100 text-violet-800"
                                : vc.signal_strength === "Moderate"
                                  ? "bg-blue-100 text-blue-800"
                                  : "bg-slate-100 text-slate-700"
                            }`}
                          >
                            {vc.signal_strength}
                          </span>
                        </div>
                        <p className="text-xs text-slate-600 leading-relaxed">{vc.detail}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Supplementary Flower Colour Analysis */}
          <div className="glass-card rounded-3xl p-6 sm:p-7 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Palette className="w-5 h-5 text-violet-600" />
                <h3 className="font-serif text-lg font-bold text-slate-900">
                  Flower Colour Analysis (Supplementary)
                </h3>
              </div>
              {result.color_analysis.selected_or_detected_colour && (
                <span className="px-3 py-1 rounded-full text-xs font-semibold bg-violet-100 text-violet-800">
                  {result.color_analysis.source === "image_extracted" ? "Detected: " : "Selected: "}
                  {result.color_analysis.selected_or_detected_colour}
                </span>
              )}
            </div>
            <p className="text-sm text-slate-600 leading-relaxed">
              {result.color_analysis.explanation}
            </p>
            {result.color_analysis.dominant_palette.length > 0 && (
              <div className="flex flex-wrap gap-2.5 pt-1">
                {result.color_analysis.dominant_palette.map((swatch, idx) => (
                  <div
                    key={`${swatch.hex}-${idx}`}
                    className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-white border border-slate-200 text-xs"
                  >
                    <span
                      className="w-4 h-4 rounded-full border border-slate-300"
                      style={{ backgroundColor: swatch.hex }}
                    />
                    <span className="font-medium text-slate-800">{swatch.label}</span>
                    <span className="font-mono text-slate-400">{swatch.percentage}%</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Session History Sidebar */}
        <aside className="lg:col-span-4 space-y-4">
          <div className="glass-card rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
                <History className="w-4 h-4 text-violet-600" />
                <span>Session History ({history.length})</span>
              </div>
              {history.length > 1 && (
                <button
                  type="button"
                  onClick={clearHistory}
                  className="inline-flex items-center gap-1 text-xs text-rose-600 hover:text-rose-800 cursor-pointer"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                  Clear
                </button>
              )}
            </div>

            <div className="space-y-2">
              {history.map((item) => {
                const active = item.id === latestPrediction.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => selectPrediction(item)}
                    className={`w-full text-left p-3 rounded-xl border transition-all cursor-pointer flex items-center gap-3 ${
                      active
                        ? "bg-violet-50 border-violet-300 shadow-sm"
                        : "bg-white border-slate-200 hover:border-violet-200"
                    }`}
                  >
                    <div className="w-9 h-9 rounded-lg bg-violet-100 text-violet-700 flex items-center justify-center shrink-0 overflow-hidden">
                      {item.previewImageUrl ? (
                        <img
                          src={item.previewImageUrl}
                          alt="Thumbnail"
                          className="w-full h-full object-cover"
                        />
                      ) : item.result.prediction_type === "measurement" ? (
                        <Ruler className="w-4 h-4" />
                      ) : (
                        <Camera className="w-4 h-4" />
                      )}
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="text-xs font-semibold text-slate-900 truncate">
                        {item.result.predicted_species_name}
                      </div>
                      <div className="text-[11px] text-slate-500 flex items-center justify-between">
                        <span>
                          {item.result.prediction_type === "measurement" ? "Measurement" : "Image"}
                        </span>
                        <span className="font-mono font-medium text-violet-700">
                          {(item.result.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </aside>
      </div>
    </section>
  );
}
