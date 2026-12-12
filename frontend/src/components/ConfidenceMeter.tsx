import { AlertCircle, CheckCircle2, Info } from "lucide-react";
import type { SpeciesKey, SpeciesProbability } from "../types/iris";

const SPECIES_COLOURS: Record<SpeciesKey, { bar: string; badge: string; ring: string }> = {
  setosa: {
    bar: "bg-gradient-to-r from-violet-500 to-purple-600",
    badge: "bg-violet-100 text-violet-800 border-violet-200",
    ring: "ring-violet-200",
  },
  versicolor: {
    bar: "bg-gradient-to-r from-indigo-500 to-violet-600",
    badge: "bg-indigo-100 text-indigo-800 border-indigo-200",
    ring: "ring-indigo-200",
  },
  virginica: {
    bar: "bg-gradient-to-r from-blue-500 to-indigo-600",
    badge: "bg-blue-100 text-blue-800 border-blue-200",
    ring: "ring-blue-200",
  },
};

export function ConfidenceMeter({
  predictedKey,
  predictedName,
  scientificName,
  confidence,
  probabilities,
  modelName,
  disclaimer,
}: {
  predictedKey: SpeciesKey;
  predictedName: string;
  scientificName: string;
  confidence: number;
  probabilities: SpeciesProbability[];
  modelName: string;
  disclaimer: string;
}) {
  const pct = (confidence * 100).toFixed(1);
  const isHigh = confidence >= 0.8;
  const isModerate = confidence >= 0.55 && confidence < 0.8;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4 p-5 rounded-2xl bg-gradient-to-br from-violet-50 via-white to-blue-50 border border-violet-200/80">
        <div>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-white border border-violet-200 text-violet-700 mb-2">
            {isHigh ? (
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            ) : (
              <AlertCircle className="w-3.5 h-3.5 text-amber-600" />
            )}
            {modelName}
          </span>
          <h2 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900">
            {predictedName}
          </h2>
          <p className="text-sm italic text-violet-700 font-medium">{scientificName}</p>
        </div>

        <div className="text-left sm:text-right">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Model Confidence
          </div>
          <div className="font-mono text-3xl sm:text-4xl font-bold text-violet-700 mt-0.5">
            {pct}%
          </div>
          <span
            className={`inline-block mt-1 px-2.5 py-0.5 rounded-full text-xs font-medium border ${
              isHigh
                ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                : isModerate
                  ? "bg-amber-50 text-amber-700 border-amber-200"
                  : "bg-rose-50 text-rose-700 border-rose-200"
            }`}
          >
            {isHigh ? "High statistical confidence" : isModerate ? "Moderate confidence" : "Low / borderline confidence"}
          </span>
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-500">
          <span>Probability Distribution (All 3 Species)</span>
          <span>Sum ≈ 100%</span>
        </div>
        {probabilities.map((item) => {
          const itemPct = item.probability * 100;
          const isTop = item.species_key === predictedKey;
          const palette = SPECIES_COLOURS[item.species_key];
          return (
            <div
              key={item.species_key}
              className={`p-3 rounded-xl border transition-all ${
                isTop ? "bg-violet-50/70 border-violet-300" : "bg-white border-slate-200/80"
              }`}
            >
              <div className="flex items-center justify-between text-sm mb-1.5">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-900">{item.display_name}</span>
                  <span className="text-xs italic text-slate-500 hidden sm:inline">
                    ({item.scientific_name})
                  </span>
                </div>
                <span className="font-mono font-semibold text-slate-800">
                  {itemPct.toFixed(1)}%
                </span>
              </div>
              <div className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${palette.bar}`}
                  style={{ width: `${Math.max(itemPct, 1.5)}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      <div className="flex items-start gap-2.5 p-3.5 rounded-xl bg-amber-50/80 border border-amber-200/80 text-xs text-amber-950 leading-relaxed">
        <Info className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold">Confidence vs. Guaranteed Correctness: </span>
          {disclaimer}
        </div>
      </div>
    </div>
  );
}
