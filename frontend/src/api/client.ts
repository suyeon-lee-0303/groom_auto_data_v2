import {
  ApiError,
  type AiAskRequest,
  type AiChartRequest,
  type AiInsightResponse,
  type DatasetSummary,
  type EdaResult,
  type RowsResponse,
  type SampleDatasetInfo,
  type SampleLoadResponse,
  type UploadResponse,
  type VisualizationsResponse,
} from "./types";

const BASE = "/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, init);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // response body wasn't JSON; fall back to statusText
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

function query(params: Record<string, string | number | undefined | null>): string {
  const usable = Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== "");
  if (usable.length === 0) return "";
  const search = new URLSearchParams(usable.map(([k, v]) => [k, String(v)]));
  return `?${search.toString()}`;
}

export function uploadDataset(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  return request<UploadResponse>("/datasets", { method: "POST", body: form });
}

export function getDatasetSummary(datasetId: string): Promise<DatasetSummary> {
  return request<DatasetSummary>(`/datasets/${datasetId}/summary`);
}

export function getDatasetEda(datasetId: string, target?: string | null): Promise<EdaResult> {
  return request<EdaResult>(`/datasets/${datasetId}/eda${query({ target })}`);
}

export function getDatasetVisualizations(
  datasetId: string,
  target?: string | null,
): Promise<VisualizationsResponse> {
  return request<VisualizationsResponse>(`/datasets/${datasetId}/visualizations${query({ target })}`);
}

export function getDatasetRows(
  datasetId: string,
  opts: { page?: number; pageSize?: number; search?: string } = {},
): Promise<RowsResponse> {
  const { page = 1, pageSize = 20, search } = opts;
  return request<RowsResponse>(
    `/datasets/${datasetId}/rows${query({ page, page_size: pageSize, search })}`,
  );
}

export function listSampleDatasets(): Promise<SampleDatasetInfo[]> {
  return request<SampleDatasetInfo[]>("/sample-datasets");
}

export function loadSampleDataset(sampleId: string, target?: string | null): Promise<SampleLoadResponse> {
  return request<SampleLoadResponse>(`/sample-datasets/${sampleId}/load${query({ target })}`, {
    method: "POST",
  });
}

export function getAiSummary(datasetId: string, target?: string | null): Promise<AiInsightResponse> {
  return request<AiInsightResponse>(`/datasets/${datasetId}/ai/summary${query({ target })}`, {
    method: "POST",
  });
}

export function getAiFeatures(datasetId: string, target: string): Promise<AiInsightResponse> {
  return request<AiInsightResponse>(`/datasets/${datasetId}/ai/features${query({ target })}`, {
    method: "POST",
  });
}

export function getAiChartInsight(
  datasetId: string,
  body: AiChartRequest,
): Promise<AiInsightResponse> {
  return request<AiInsightResponse>(`/datasets/${datasetId}/ai/charts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function askAi(datasetId: string, body: AiAskRequest): Promise<AiInsightResponse> {
  return request<AiInsightResponse>(`/datasets/${datasetId}/ai/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
