import { useCallback, useEffect, useRef, useState } from "react";
import * as api from "../api/client";
import { ApiError, type ChartItem, type ColumnInfo, type DatasetSummaryCore, type EdaResult } from "../api/types";

const STORAGE_KEY = "ai-data-insight:last-dataset";

interface PersistedDataset {
  datasetId: string;
  filename: string;
  target: string | null;
}

export interface DatasetState {
  datasetId: string | null;
  filename: string | null;
  columns: ColumnInfo[];
  target: string | null;
  summary: DatasetSummaryCore | null;
  eda: EdaResult | null;
  charts: ChartItem[];
  analysisLoading: boolean;
  analysisError: string | null;
  loadError: string | null;
  loadingSource: "upload" | "sample" | "restore" | null;
}

const initialState: DatasetState = {
  datasetId: null,
  filename: null,
  columns: [],
  target: null,
  summary: null,
  eda: null,
  charts: [],
  analysisLoading: false,
  analysisError: null,
  loadError: null,
  loadingSource: null,
};

export function useDataset() {
  const [state, setState] = useState<DatasetState>(initialState);
  const requestIdRef = useRef(0);

  const runAnalysis = useCallback(async (datasetId: string, target: string | null) => {
    const requestId = ++requestIdRef.current;
    setState((s) => ({ ...s, analysisLoading: true, analysisError: null }));
    try {
      const [summary, eda, viz] = await Promise.all([
        api.getDatasetSummary(datasetId),
        api.getDatasetEda(datasetId, target),
        api.getDatasetVisualizations(datasetId, target),
      ]);
      if (requestId !== requestIdRef.current) return;
      setState((s) => ({ ...s, summary, eda, charts: viz.charts, analysisLoading: false }));
    } catch (err) {
      if (requestId !== requestIdRef.current) return;
      const message = err instanceof ApiError ? err.message : "분석 중 오류가 발생했습니다.";
      setState((s) => ({ ...s, analysisLoading: false, analysisError: message }));
    }
  }, []);

  const selectDataset = useCallback(
    (datasetId: string, filename: string, columns: ColumnInfo[], target: string | null) => {
      setState((s) => ({
        ...s,
        datasetId,
        filename,
        columns,
        target,
        summary: null,
        eda: null,
        charts: [],
        loadError: null,
      }));
      const persisted: PersistedDataset = { datasetId, filename, target };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(persisted));
      void runAnalysis(datasetId, target);
    },
    [runAnalysis],
  );

  const loadFromUpload = useCallback(
    async (file: File) => {
      setState((s) => ({ ...s, loadingSource: "upload", loadError: null }));
      try {
        const res = await api.uploadDataset(file);
        setState((s) => ({ ...s, loadingSource: null }));
        selectDataset(res.dataset_id, res.filename, res.columns, null);
      } catch (err) {
        const message = err instanceof ApiError ? err.message : "파일 업로드 중 오류가 발생했습니다.";
        setState((s) => ({ ...s, loadingSource: null, loadError: message }));
      }
    },
    [selectDataset],
  );

  const loadFromSample = useCallback(
    async (sampleId: string) => {
      setState((s) => ({ ...s, loadingSource: "sample", loadError: null }));
      try {
        const res = await api.loadSampleDataset(sampleId);
        setState((s) => ({ ...s, loadingSource: null }));
        selectDataset(res.dataset_id, res.filename, res.columns, res.target);
      } catch (err) {
        const message =
          err instanceof ApiError ? err.message : "샘플 데이터를 불러오는 중 오류가 발생했습니다.";
        setState((s) => ({ ...s, loadingSource: null, loadError: message }));
      }
    },
    [selectDataset],
  );

  const setTarget = useCallback(
    (target: string | null) => {
      setState((s) => {
        if (!s.datasetId) return s;
        const persisted: PersistedDataset = { datasetId: s.datasetId, filename: s.filename ?? "", target };
        localStorage.setItem(STORAGE_KEY, JSON.stringify(persisted));
        return { ...s, target };
      });
      if (state.datasetId) void runAnalysis(state.datasetId, target);
    },
    [state.datasetId, runAnalysis],
  );

  const clearDataset = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY);
    requestIdRef.current += 1;
    setState(initialState);
  }, []);

  // Attempt to restore the last-loaded dataset on first mount (survives page
  // refresh as long as the backend's in-memory store still has it).
  useEffect(() => {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    let persisted: PersistedDataset;
    try {
      persisted = JSON.parse(raw);
    } catch {
      localStorage.removeItem(STORAGE_KEY);
      return;
    }

    setState((s) => ({ ...s, loadingSource: "restore" }));
    api
      .getDatasetRows(persisted.datasetId, { page: 1, pageSize: 1 })
      .then((rows) => {
        setState((s) => ({ ...s, loadingSource: null }));
        selectDataset(persisted.datasetId, persisted.filename, rows.columns, persisted.target);
      })
      .catch(() => {
        localStorage.removeItem(STORAGE_KEY);
        setState((s) => ({ ...s, loadingSource: null }));
      });
    // run once on mount only
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return { state, loadFromUpload, loadFromSample, setTarget, clearDataset };
}
