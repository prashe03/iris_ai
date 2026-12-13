import { useRef, useState } from "react";
import {
  AlertTriangle,
  Camera,
  ImagePlus,
  Loader2,
  RefreshCw,
  Sparkles,
  Trash2,
} from "lucide-react";
import type { ImagePredictionResponse } from "../types/iris";
import { predictByImage } from "../services/api";

const ACCEPTED_TYPES = ["image/jpeg", "image/jpg", "image/png"];

export function ImageUploadPanel({
  onPredicted,
}: {
  onPredicted: (result: ImagePredictionResponse, previewUrl: string) => void;
}) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleFile = (file: File | undefined) => {
    setError(null);
    if (!file) return;

    const extOk = /\.(jpe?g|png)$/i.test(file.name);
    const typeOk = ACCEPTED_TYPES.includes(file.type) || extOk;
    if (!typeOk) {
      setError("Please choose a valid JPG, JPEG, or PNG image file.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("Image file must be under 10 MB.");
      return;
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    const url = URL.createObjectURL(file);
    setSelectedFile(file);
    setPreviewUrl(url);
  };

  const handleRemove = () => {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    setSelectedFile(null);
    setPreviewUrl(null);
    setError(null);
    if (inputRef.current) {
      inputRef.current.value = "";
    }
  };

  const handleClassify = async () => {
    if (!selectedFile || !previewUrl) {
      setError("Please upload a flower image first.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const result = await predictByImage(selectedFile);
      // Read persistent data URL for session history thumbnail
      const reader = new FileReader();
      reader.onload = () => {
        const persistentUrl = typeof reader.result === "string" ? reader.result : previewUrl;
        onPredicted(result, persistentUrl);
      };
      reader.onerror = () => {
        onPredicted(result, previewUrl);
      };
      reader.readAsDataURL(selectedFile);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Image classification failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-sm font-semibold text-violet-950">
          <Camera className="w-4 h-4 text-violet-600" />
          <span>Upload Iris Flower Photograph (JPG, JPEG, PNG)</span>
        </div>
        <span className="text-xs text-slate-500">
          Analyzed by PyTorch ResNet18 + Grad-CAM
        </span>
      </div>

      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,image/jpeg,image/png"
        onChange={(e) => handleFile(e.target.files?.[0])}
        className="hidden"
      />

      {!previewUrl ? (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragActive(true);
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragActive(false);
            handleFile(e.dataTransfer.files?.[0]);
          }}
          onClick={() => inputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              inputRef.current?.click();
            }
          }}
          className={`flex flex-col items-center justify-center text-center p-10 rounded-2xl border-2 border-dashed transition-all cursor-pointer ${
            dragActive
              ? "border-violet-600 bg-violet-50/90"
              : "border-violet-200 bg-violet-50/40 hover:border-violet-400 hover:bg-violet-50/70"
          }`}
        >
          <div className="w-14 h-14 rounded-2xl bg-white shadow-sm border border-violet-200 flex items-center justify-center text-violet-600 mb-3">
            <ImagePlus className="w-7 h-7" />
          </div>
          <p className="text-sm font-semibold text-slate-900">
            Click to browse or drag &amp; drop an iris flower photo
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Supports JPG, JPEG, and PNG up to 10 MB. Clear close-ups work best.
          </p>
        </div>
      ) : (
        <div className="rounded-2xl border border-violet-200 bg-white p-4 space-y-4">
          <div className="relative rounded-xl overflow-hidden bg-slate-100 max-h-80 flex items-center justify-center">
            <img
              src={previewUrl}
              alt="Selected iris flower preview"
              className="max-h-80 w-auto object-contain"
            />
          </div>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="text-xs text-slate-600">
              <span className="font-semibold text-slate-900">{selectedFile?.name}</span>{" "}
              <span className="text-slate-400">
                ({((selectedFile?.size || 0) / 1024).toFixed(1)} KB)
              </span>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => inputRef.current?.click()}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-violet-50 text-violet-700 hover:bg-violet-100 border border-violet-200 cursor-pointer"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Replace
              </button>
              <button
                type="button"
                onClick={handleRemove}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200 cursor-pointer"
              >
                <Trash2 className="w-3.5 h-3.5" />
                Remove
              </button>
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="flex items-start gap-2.5 p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-sm text-rose-800">
          <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          disabled={!selectedFile || loading}
          onClick={handleClassify}
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-violet-600 to-blue-600 hover:from-violet-700 hover:to-blue-700 text-white font-semibold text-sm shadow-md shadow-violet-200 disabled:opacity-50 transition-all cursor-pointer"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Analyzing Image with ResNet18...</span>
            </>
          ) : (
            <>
              <Sparkles className="w-4 h-4" />
              <span>Classify Image</span>
            </>
          )}
        </button>

        <p className="text-xs text-slate-500">
          Model trained on a dedicated iNaturalist research-grade Iris photo dataset.
        </p>
      </div>
    </div>
  );
}
