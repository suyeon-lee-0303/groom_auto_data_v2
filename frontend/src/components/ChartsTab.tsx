import { useState } from "react";
import * as api from "../api/client";
import { ApiError, type ChartItem } from "../api/types";
import { PlotlyChart } from "./PlotlyChart";

interface ChartsTabProps {
  datasetId: string;
  target: string | null;
  charts: ChartItem[];
  loading: boolean;
  error: string | null;
}

const CHART_LABELS: Record<string, string> = {
  histogram: "분포 확인",
  box_plot: "이상치 탐지",
  correlation_heatmap: "변수 관계 분석",
  missing_value_matrix: "데이터 품질 진단",
  category_bar_chart: "빈도 분석",
  scatter_plot: "변수 간 관계",
  pair_plot: "다변량 탐색",
};

const MAX_COLUMNS_SHOWN = 4;

function formatColumns(columns: string[]): string {
  if (columns.length <= MAX_COLUMNS_SHOWN) return columns.join(", ");
  const shown = columns.slice(0, MAX_COLUMNS_SHOWN).join(", ");
  return `${shown} 외 ${columns.length - MAX_COLUMNS_SHOWN}개`;
}

function ChartAiButton({
  datasetId,
  target,
  chart,
}: {
  datasetId: string;
  target: string | null;
  chart: ChartItem;
}) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleClick() {
    if (open && text) {
      setOpen(false);
      return;
    }
    setOpen(true);
    if (text) return;
    setLoading(true);
    setError(null);
    try {
      const title =
        typeof chart.figure.layout?.title === "string"
          ? chart.figure.layout.title
          : (chart.figure.layout?.title as { text?: string } | undefined)?.text;
      const res = await api.getAiChartInsight(datasetId, {
        chart_type: chart.type,
        columns: chart.columns,
        title: title ?? CHART_LABELS[chart.type] ?? chart.type,
        target,
      });
      setText(res.markdown);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "AI 해석 요청 실패");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mt-3 border-t border-slate-100 pt-3 dark:border-slate-800">
      <button
        type="button"
        onClick={handleClick}
        disabled={loading}
        className="rounded-lg border border-indigo-200 px-2.5 py-1 text-xs font-medium text-indigo-700 hover:bg-indigo-50 disabled:opacity-50 dark:border-indigo-800 dark:text-indigo-300 dark:hover:bg-indigo-950"
      >
        {loading ? "해석 중..." : open ? "해석 닫기" : "AI 해석"}
      </button>
      {open && error && <p className="mt-2 text-xs text-red-500">{error}</p>}
      {open && text && (
        <p className="mt-2 whitespace-pre-wrap text-xs leading-relaxed text-slate-600 dark:text-slate-300">
          {text}
        </p>
      )}
    </div>
  );
}

export function ChartsTab({ datasetId, target, charts, loading, error }: ChartsTabProps) {
  if (loading && charts.length === 0) {
    return <p className="text-sm text-slate-400">차트를 생성하는 중...</p>;
  }
  if (error) {
    return <p className="text-sm text-red-500">{error}</p>;
  }
  if (charts.length === 0) {
    return <p className="text-sm text-slate-400">표시할 시각화가 없습니다.</p>;
  }

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      {charts.map((chart, i) => (
        <div
          key={`${chart.type}-${i}`}
          className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
        >
          <div className="mb-2 flex items-center justify-between gap-3">
            <span className="shrink-0 text-sm font-semibold text-slate-700 dark:text-slate-200">
              {CHART_LABELS[chart.type] ?? chart.type}
            </span>
            <span className="truncate text-xs text-slate-400" title={chart.columns.join(", ")}>
              {formatColumns(chart.columns)}
            </span>
          </div>
          <PlotlyChart figure={chart.figure} />
          <ChartAiButton datasetId={datasetId} target={target} chart={chart} />
        </div>
      ))}
    </div>
  );
}
