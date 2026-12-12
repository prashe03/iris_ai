export type SpeciesKey = "setosa" | "versicolor" | "virginica";
export type FlowerColour = "Purple" | "Blue" | "Violet" | "White" | "Yellow";

export interface SpeciesProbability {
  species_key: SpeciesKey;
  display_name: string;
  scientific_name: string;
  probability: number;
}

export interface FeatureContribution {
  feature: string;
  label: string;
  value: number;
  predicted_species_mean: number;
  predicted_species_range: string;
  z_score: number;
  importance_weight: number;
  interpretation: string;
}

export interface DominantColorSwatch {
  hex: string;
  label: string;
  percentage: number;
}

export interface ColorAnalysisResult {
  selected_or_detected_colour: string | null;
  source: "user_selected" | "image_extracted" | "not_provided";
  is_supplementary_only: boolean;
  typical_for_predicted_species: boolean | null;
  explanation: string;
  dominant_palette: DominantColorSwatch[];
}

export interface MeasurementPredictionResponse {
  prediction_type: "measurement";
  predicted_species_key: SpeciesKey;
  predicted_species_name: string;
  scientific_name: string;
  confidence: number;
  probabilities: SpeciesProbability[];
  measurement_summary: {
    sepal_length: number;
    sepal_width: number;
    petal_length: number;
    petal_width: number;
  };
  explanation_summary: string;
  feature_contributions: FeatureContribution[];
  color_analysis: ColorAnalysisResult;
  model_name: string;
  disclaimer: string;
}

export interface VisualCharacteristic {
  title: string;
  detail: string;
  signal_strength: "High" | "Moderate" | "Supporting";
}

export interface ImagePredictionResponse {
  prediction_type: "image";
  predicted_species_key: SpeciesKey;
  predicted_species_name: string;
  scientific_name: string;
  confidence: number;
  probabilities: SpeciesProbability[];
  gradcam_overlay_base64: string;
  visual_characteristics: VisualCharacteristic[];
  explanation_summary: string;
  color_analysis: ColorAnalysisResult;
  model_name: string;
  image_dimensions: {
    width: number;
    height: number;
  };
  disclaimer: string;
}

export type PredictionEntry = {
  id: string;
  timestamp: string;
  previewImageUrl?: string;
  result: MeasurementPredictionResponse | ImagePredictionResponse;
};

export interface DatasetRecord {
  id: number;
  sepal_length: number;
  sepal_width: number;
  petal_length: number;
  petal_width: number;
  species: SpeciesKey;
  display_name: string;
}

export interface DistributionBin {
  range: string;
  min: number;
  max: number;
  setosa: number;
  versicolor: number;
  virginica: number;
}

export interface FeatureStat {
  mean: number;
  std: number;
  min: number;
  max: number;
  median?: number;
}

export interface SpeciesSummaryItem {
  species: SpeciesKey;
  display_name: string;
  scientific_name: string;
  count: number;
  sepal_length: FeatureStat;
  sepal_width: FeatureStat;
  petal_length: FeatureStat;
  petal_width: FeatureStat;
}

export interface DatasetStatsResponse {
  overview: {
    total_records: number;
    num_features: number;
    num_classes: number;
    missing_values: number;
    class_balance: Record<SpeciesKey, number>;
  };
  distributions: Record<string, DistributionBin[]>;
  species_summary: SpeciesSummaryItem[];
  comparison_by_feature: Array<{
    feature: string;
    label: string;
    setosa: number;
    versicolor: number;
    virginica: number;
  }>;
  image_dataset_summary: {
    name: string;
    source: string;
    total_images: number;
    train_images: number;
    val_images: number;
    test_images: number;
    species_counts: Record<
      SpeciesKey,
      { total: number; train: number; val: number; test: number }
    >;
    note: string;
  } | null;
}

export interface SpeciesPhoto {
  url: string;
  attribution: string;
  license_code: string;
  observation_url: string;
  taxon_name: string;
}

export interface SpeciesEducationalItem {
  key: SpeciesKey;
  display_name: string;
  scientific_name: string;
  common_names: string[];
  family: string;
  native_region: string;
  common_colours: string[];
  short_summary: string;
  physical_characteristics: string;
  sepal_petal_differences: string;
  distinction_guide: string;
  interesting_facts: string[];
  photos: SpeciesPhoto[];
  measurement_ranges: Record<string, FeatureStat>;
}

export interface ModelMetricsResponse {
  tabular: {
    dataset: {
      name: string;
      total_records: number;
      train_records: number;
      test_records: number;
      features: string[];
      classes: SpeciesKey[];
      missing_values: number;
    };
    selected_model: string;
    test_accuracy: number;
    test_precision_macro: number;
    test_recall_macro: number;
    test_f1_macro: number;
    confusion_matrix: number[][];
    per_class_report: Record<
      SpeciesKey,
      { precision: number; recall: number; f1_score: number; support: number }
    >;
    model_comparisons: Array<{
      model_name: string;
      cv_accuracy_mean: number;
      cv_accuracy_std: number;
      test_accuracy: number;
      test_macro_f1: number;
    }>;
    feature_importance: Record<string, number>;
    plots: Record<string, string>;
    trained_at: string;
  } | null;
  image: {
    architecture: string;
    dataset: DatasetStatsResponse["image_dataset_summary"];
    best_val_accuracy: number;
    test_loss: number;
    test_accuracy: number;
    test_precision_macro: number;
    test_recall_macro: number;
    test_f1_macro: number;
    confusion_matrix: number[][];
    per_class_report: Record<
      SpeciesKey,
      { precision: number; recall: number; f1_score: number; support: number }
    >;
    training_history: Array<{
      epoch: number;
      train_loss: number;
      train_accuracy: number;
      val_loss: number;
      val_accuracy: number;
    }>;
    plots: Record<string, string>;
    trained_at: string;
  } | null;
}
