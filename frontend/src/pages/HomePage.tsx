import { Link } from "react-router-dom";
import {
  ArrowRight,
  Camera,
  CheckCircle2,
  Flower2,
  Ruler,
  Sparkles,
} from "lucide-react";
import { BotanicalIllustration } from "../components/BotanicalLogo";

export function HomePage() {
  return (
    <div className="space-y-12 animate-fade-up">
      {/* Hero Section */}
      <section className="glass-card rounded-3xl p-6 sm:p-10 lg:p-12 overflow-hidden relative">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-violet-100/90 text-violet-800 text-xs font-semibold tracking-wide border border-violet-200">
              <Sparkles className="w-3.5 h-3.5 text-violet-600" />
              <span>Dual-Pipeline Botanical Classifier</span>
            </div>

            <h1 className="font-serif text-3xl sm:text-5xl font-bold text-slate-900 leading-tight">
              Intelligent{" "}
              <span className="bg-gradient-to-r from-violet-700 via-indigo-600 to-blue-600 bg-clip-text text-transparent">
                Iris Flower
              </span>{" "}
              Classification System
            </h1>

            <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl">
              Identify <em>Iris setosa</em>, <em>Iris versicolor</em>, and{" "}
              <em>Iris virginica</em> using calibrated morphological machine learning or
              deep-learning image recognition—complete with probability distributions, Grad-CAM
              attention maps, and interactive dataset exploration.
            </p>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <Link
                to="/classifier"
                className="inline-flex items-center gap-2 px-6 py-3.5 rounded-2xl bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-700 hover:to-indigo-700 text-white font-semibold text-sm shadow-lg shadow-violet-200 transition-all"
              >
                <Sparkles className="w-4 h-4" />
                <span>Launch AI Classifier</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/explore"
                className="inline-flex items-center gap-2 px-5 py-3.5 rounded-2xl bg-white hover:bg-violet-50 text-slate-700 font-semibold text-sm border border-slate-200 transition-all"
              >
                <Flower2 className="w-4 h-4 text-indigo-600" />
                <span>Learn Species</span>
              </Link>
            </div>
          </div>

          <div className="lg:col-span-5 flex justify-center">
            <div className="w-full max-w-sm rounded-3xl bg-gradient-to-br from-violet-50/90 to-blue-50/90 border border-violet-200/70 p-4 shadow-inner">
              <BotanicalIllustration />
              <p className="text-center text-xs text-slate-500 mt-1">
                Iris floral morphology: upright inner petals (standards) &amp; spreading outer sepals (falls)
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Two Classification Modes */}
      <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="glass-card rounded-3xl p-7 flex flex-col justify-between space-y-5 hover:border-violet-300 transition-all">
          <div className="space-y-3">
            <div className="w-12 h-12 rounded-2xl bg-violet-100 text-violet-700 flex items-center justify-center">
              <Ruler className="w-6 h-6" />
            </div>
            <h2 className="font-serif text-2xl font-bold text-slate-900">
              Measurement-Based Prediction
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Enter Sepal Length, Sepal Width, Petal Length, and Petal Width in centimeters, plus
              optional Flower Colour context. Our calibrated Scikit-learn classifier predicts the
              species and explains which measurements drove the decision.
            </p>
            <ul className="space-y-1.5 text-xs text-slate-600 pt-1">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-violet-600" />
                Strict input validation &amp; z-score feature interpretation
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-violet-600" />
                Supplementary Flower Colour analysis (Purple, Blue, Violet, White, Yellow)
              </li>
            </ul>
          </div>
          <div>
            <Link
              to="/classifier?mode=measurement"
              className="inline-flex items-center gap-2 text-sm font-semibold text-violet-700 hover:text-violet-900"
            >
              <span>Try Measurement Classifier</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>

        <div className="glass-card rounded-3xl p-7 flex flex-col justify-between space-y-5 hover:border-blue-300 transition-all">
          <div className="space-y-3">
            <div className="w-12 h-12 rounded-2xl bg-blue-100 text-blue-700 flex items-center justify-center">
              <Camera className="w-6 h-6" />
            </div>
            <h2 className="font-serif text-2xl font-bold text-slate-900">
              Image-Based Vision Recognition
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Upload any JPG, JPEG, or PNG iris photograph. A transfer-learned PyTorch ResNet18
              network trained on a separate iNaturalist botanical image dataset analyzes petal
              geometry, veining, and throat signals with a live Grad-CAM heatmap.
            </p>
            <ul className="space-y-1.5 text-xs text-slate-600 pt-1">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-blue-600" />
                Separate real-photo dataset (never confused with numerical CSV)
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-blue-600" />
                Automatic HSV dominant colour swatches &amp; visual attention cues
              </li>
            </ul>
          </div>
          <div>
            <Link
              to="/classifier?mode=image"
              className="inline-flex items-center gap-2 text-sm font-semibold text-blue-700 hover:text-blue-900"
            >
              <span>Try Image Classifier</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
