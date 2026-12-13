import React, { createContext, useContext, useState } from "react";
import type {
  ImagePredictionResponse,
  MeasurementPredictionResponse,
  PredictionEntry,
} from "../types/iris";

interface PredictionContextValue {
  latestPrediction: PredictionEntry | null;
  history: PredictionEntry[];
  recordPrediction: (
    result: MeasurementPredictionResponse | ImagePredictionResponse,
    previewImageUrl?: string
  ) => PredictionEntry;
  selectPrediction: (entry: PredictionEntry) => void;
  clearHistory: () => void;
}

const PredictionContext = createContext<PredictionContextValue | undefined>(undefined);

export function PredictionProvider({ children }: { children: React.ReactNode }) {
  const [history, setHistory] = useState<PredictionEntry[]>([]);
  const [latestPrediction, setLatestPrediction] = useState<PredictionEntry | null>(null);

  const recordPrediction = (
    result: MeasurementPredictionResponse | ImagePredictionResponse,
    previewImageUrl?: string
  ): PredictionEntry => {
    const entry: PredictionEntry = {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
      timestamp: new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      }),
      previewImageUrl,
      result,
    };
    setLatestPrediction(entry);
    setHistory((prev) => [entry, ...prev].slice(0, 10));
    return entry;
  };

  const selectPrediction = (entry: PredictionEntry) => {
    setLatestPrediction(entry);
  };

  const clearHistory = () => {
    setHistory([]);
    setLatestPrediction(null);
  };

  return (
    <PredictionContext.Provider
      value={{
        latestPrediction,
        history,
        recordPrediction,
        selectPrediction,
        clearHistory,
      }}
    >
      {children}
    </PredictionContext.Provider>
  );
}

export function usePredictionStore() {
  const ctx = useContext(PredictionContext);
  if (!ctx) {
    throw new Error("usePredictionStore must be used inside PredictionProvider");
  }
  return ctx;
}
