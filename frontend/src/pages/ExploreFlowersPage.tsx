import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  ExternalLink,
  Flower2,
  Loader2,
  MapPin,
  Palette,
  Ruler,
  Sparkles,
} from "lucide-react";
import { fetchSpeciesGuide } from "../services/api";
import type { SpeciesEducationalItem } from "../types/iris";

export function ExploreFlowersPage() {
  const [speciesList, setSpeciesList] = useState<SpeciesEducationalItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activePhotoIdx, setActivePhotoIdx] = useState<Record<string, number>>({});

  useEffect(() => {
    fetchSpeciesGuide()
      .then((res) => setSpeciesList(res.species))
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load species guide."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20 text-violet-700 gap-2">
        <Loader2 className="w-5 h-5 animate-spin" />
        <span className="text-sm font-medium">Loading botanical species guide...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="glass-card rounded-2xl p-6 flex items-center gap-3 text-rose-800 border-rose-200">
        <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0" />
        <span className="text-sm">{error}</span>
      </div>
    );
  }

  return (
    <div className="space-y-10 animate-fade-up">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-violet-100 text-violet-800 text-xs font-semibold mb-2">
            <Flower2 className="w-3.5 h-3.5" />
            <span>Botanical Reference Guide</span>
          </div>
          <h1 className="font-serif text-3xl sm:text-4xl font-bold text-slate-900">
            Explore the Three Iris Species
          </h1>
          <p className="text-sm sm:text-base text-slate-600 mt-1 max-w-3xl">
            Study the physical anatomy, sepal (&ldquo;falls&rdquo;) vs. petal (&ldquo;standards&rdquo;)
            differences, typical measurement ranges, common colours, and visual cues used to
            distinguish <em>Iris setosa</em>, <em>Iris versicolor</em>, and <em>Iris virginica</em>.
          </p>
        </div>
        <Link
          to="/classifier"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-violet-600 hover:bg-violet-700 text-white text-xs font-semibold shadow-sm self-start"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>Test in Classifier</span>
        </Link>
      </div>

      {/* Detailed Cards for Each Species */}
      <div className="space-y-8">
        {speciesList.map((sp) => {
          const photoIndex = activePhotoIdx[sp.key] ?? 0;
          const activePhoto = sp.photos[photoIndex] || sp.photos[0];
          const ranges = sp.measurement_ranges || {};

          return (
            <article key={sp.key} className="glass-card rounded-3xl p-6 sm:p-8 space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                {/* Photo & Gallery Switcher */}
                <div className="lg:col-span-5 space-y-3">
                  <div className="rounded-2xl overflow-hidden border border-violet-200/80 bg-slate-100 aspect-[4/3] relative">
                    {activePhoto ? (
                      <img
                        src={activePhoto.url}
                        alt={sp.display_name}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-slate-400 text-xs">
                        Photo unavailable
                      </div>
                    )}
                  </div>

                  {sp.photos.length > 1 && (
                    <div className="flex items-center gap-2">
                      {sp.photos.map((photo, idx) => (
                        <button
                          key={photo.url}
                          type="button"
                          onClick={() => setActivePhotoIdx((prev) => ({ ...prev, [sp.key]: idx }))}
                          className={`w-16 h-12 rounded-xl overflow-hidden border-2 transition-all cursor-pointer ${
                            idx === photoIndex
                              ? "border-violet-600 scale-105"
                              : "border-transparent opacity-70 hover:opacity-100"
                          }`}
                        >
                          <img
                            src={photo.url}
                            alt={`${sp.display_name} sample ${idx + 1}`}
                            className="w-full h-full object-cover"
                          />
                        </button>
                      ))}
                    </div>
                  )}

                  {activePhoto && (
                    <div className="flex items-center justify-between text-[11px] text-slate-500">
                      <span className="truncate pr-2">
                        Photo: {activePhoto.attribution} ({activePhoto.license_code})
                      </span>
                      <a
                        href={activePhoto.observation_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-violet-700 hover:underline shrink-0"
                      >
                        iNaturalist <ExternalLink className="w-3 h-3" />
                      </a>
                    </div>
                  )}
                </div>

                {/* Botanical Details */}
                <div className="lg:col-span-7 space-y-5">
                  <div>
                    <div className="flex flex-wrap items-center gap-2 mb-1">
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-violet-100 text-violet-800">
                        {sp.family}
                      </span>
                      <span className="inline-flex items-center gap-1 text-xs text-slate-500">
                        <MapPin className="w-3.5 h-3.5 text-violet-500" />
                        {sp.native_region}
                      </span>
                    </div>
                    <h2 className="font-serif text-2xl sm:text-3xl font-bold text-slate-900">
                      {sp.display_name}
                    </h2>
                    <p className="text-sm italic text-violet-700 font-medium">
                      Scientific Name: {sp.scientific_name} · Also known as {sp.common_names.join(", ")}
                    </p>
                  </div>

                  <p className="text-sm text-slate-700 leading-relaxed">{sp.short_summary}</p>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="p-4 rounded-2xl bg-violet-50/60 border border-violet-200/70 space-y-1.5">
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-violet-900">
                        Physical Characteristics
                      </h3>
                      <p className="text-xs text-slate-700 leading-relaxed">
                        {sp.physical_characteristics}
                      </p>
                    </div>
                    <div className="p-4 rounded-2xl bg-blue-50/60 border border-blue-200/70 space-y-1.5">
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-blue-900">
                        Sepal vs. Petal Differences
                      </h3>
                      <p className="text-xs text-slate-700 leading-relaxed">
                        {sp.sepal_petal_differences}
                      </p>
                    </div>
                  </div>

                  {/* Typical Measurement Ranges */}
                  {Object.keys(ranges).length > 0 && (
                    <div className="space-y-2">
                      <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-500">
                        <Ruler className="w-3.5 h-3.5 text-violet-600" />
                        <span>Typical Measurement Ranges (Fisher&apos;s Dataset)</span>
                      </div>
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                        {(["sepal_length", "sepal_width", "petal_length", "petal_width"] as const).map(
                          (feat) => {
                            const stat = ranges[feat];
                            if (!stat) return null;
                            return (
                              <div
                                key={feat}
                                className="p-3 rounded-xl bg-white border border-slate-200/80"
                              >
                                <div className="text-[11px] text-slate-500 capitalize">
                                  {feat.replace("_", " ")}
                                </div>
                                <div className="font-mono text-sm font-bold text-slate-900 mt-0.5">
                                  {stat.min.toFixed(1)}–{stat.max.toFixed(1)} cm
                                </div>
                                <div className="text-[10px] text-violet-700 font-mono">
                                  mean {stat.mean.toFixed(2)} cm
                                </div>
                              </div>
                            );
                          }
                        )}
                      </div>
                    </div>
                  )}

                  {/* Colours + Distinction */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-500">
                        <Palette className="w-3.5 h-3.5 text-violet-600" />
                        <span>Common Colours</span>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {sp.common_colours.map((col) => (
                          <span
                            key={col}
                            className="px-2.5 py-1 rounded-lg bg-white border border-violet-200 text-xs font-medium text-slate-700"
                          >
                            {col}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div className="space-y-1.5">
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                        How to Distinguish It
                      </h3>
                      <p className="text-xs text-slate-600 leading-relaxed">{sp.distinction_guide}</p>
                    </div>
                  </div>

                  {/* Interesting Facts */}
                  <div className="p-4 rounded-2xl bg-white border border-slate-200/80 space-y-2">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Interesting Facts
                    </h3>
                    <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                      {sp.interesting_facts.map((fact) => (
                        <li key={fact}>{fact}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
}
