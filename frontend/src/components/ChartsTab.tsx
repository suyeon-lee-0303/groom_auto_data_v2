import type { ChartItem } from "../api/types";
import { PlotlyChart } from "./PlotlyChart";

interface ChartsTabProps {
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

export function ChartsTab({ charts, loading, error }: ChartsTabProps) {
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
        </div>
      ))}
    </div>
  );
}
