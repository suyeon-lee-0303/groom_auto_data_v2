export type SemanticType = "numeric" | "categorical" | "datetime";

export interface ColumnInfo {
  name: string;
  dtype: string;
  semantic_type: SemanticType;
  is_binary: boolean;
  is_id_like: boolean;
  is_high_cardinality: boolean;
  n_unique: number;
  n_missing: number;
  missing_ratio: number;
}

export interface UploadResponse {
  dataset_id: string;
  filename: string;
  n_rows: number;
  n_columns: number;
  columns: ColumnInfo[];
}

export interface DatasetSummaryCore {
  n_rows: number;
  n_columns: number;
  memory_usage_bytes: number;
  dtype_counts: Record<string, number>;
  n_missing_total: number;
  n_duplicate_rows: number;
  n_numeric_columns: number;
  n_categorical_columns: number;
  n_binary_columns: number;
  n_id_like_columns: number;
  n_high_cardinality_columns: number;
}

export interface DatasetSummary extends DatasetSummaryCore {
  dataset_id: string;
  filename: string;
}

export interface PlotlyFigure {
  data: unknown[];
  layout: Record<string, unknown>;
}

export interface ChartItem {
  type: string;
  columns: string[];
  purpose: string;
  figure: PlotlyFigure;
}

export interface VisualizationsResponse {
  dataset_id: string;
  charts: ChartItem[];
}

export interface MissingValuesResult {
  per_column: Record<string, { n_missing: number; missing_ratio: number }>;
  has_missing: boolean;
  matrix: {
    columns: string[];
    values: number[][];
    n_rows_shown: number;
    n_rows_total: number;
  };
}

export interface OutlierColumnResult {
  q1: number;
  median: number;
  q3: number;
  iqr: number;
  lower_bound: number;
  upper_bound: number;
  min: number;
  max: number;
  n_outliers: number;
  outlier_ratio: number;
  outlier_values: number[];
}

export interface DistributionColumnResult {
  mean: number;
  std: number;
  min: number;
  max: number;
  skew: number;
  kurtosis: number;
  histogram: { counts: number[]; bin_edges: number[] };
}

export interface CorrelationResult {
  columns: string[];
  pearson: (number | null)[][];
  spearman: (number | null)[][];
}

export interface CategoryColumnResult {
  categories: string[];
  counts: number[];
  n_unique: number;
}

export interface FeatureImportanceResult {
  task_type: "regression" | "classification";
  target: string;
  features: { name: string; importance: number }[];
}

export interface EdaResult {
  missing_values: MissingValuesResult;
  outliers: Record<string, OutlierColumnResult>;
  distribution: Record<string, DistributionColumnResult>;
  correlation: CorrelationResult | null;
  categories: Record<string, CategoryColumnResult>;
  feature_importance: FeatureImportanceResult | null;
}

export interface RowsResponse {
  dataset_id: string;
  columns: ColumnInfo[];
  rows: Record<string, unknown>[];
  n_rows_total: number;
  n_rows_filtered: number;
  page: number;
  page_size: number;
  n_pages: number;
}

export interface SampleDatasetInfo {
  id: string;
  name: string;
  description: string;
  default_target: string | null;
}

export interface SampleLoadResponse {
  dataset_id: string;
  sample_id: string;
  name: string;
  filename: string;
  target: string | null;
  columns: ColumnInfo[];
  summary: DatasetSummaryCore;
  visualizations: { charts: ChartItem[] };
}

export interface AiInsightResponse {
  dataset_id: string;
  markdown: string;
  model: string | null;
}

export interface AiChartRequest {
  chart_type: string;
  columns: string[];
  title?: string | null;
  target?: string | null;
}

export interface AiChatTurn {
  role: "user" | "assistant";
  content: string;
}

export interface AiAskRequest {
  question: string;
  target?: string | null;
  history?: AiChatTurn[];
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}
