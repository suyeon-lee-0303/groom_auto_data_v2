import { useState } from "react";
import * as api from "../api/client";
import type { ColumnInfo, DatasetSummaryCore, EdaResult } from "../api/types";
import { AiInsightPanel } from "./AiInsightPanel";
import { StatCard } from "./StatCard";

interface SummaryTabProps {
  datasetId: string;
  columns: ColumnInfo[];
  target: string | null;
  onTargetChange: (target: string | null) => void;
  summary: DatasetSummaryCore | null;
  eda: EdaResult | null;
  loading: boolean;
  error: string | null;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  const units = ["KB", "MB", "GB"];
  let value = bytes / 1024;
  let unitIndex = 0;
  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex += 1;
  }
  return `${value.toFixed(2)} ${units[unitIndex]}`;
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
      <h3 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-200">{title}</h3>
      {children}
    </section>
  );
}

export function SummaryTab({
  datasetId,
  columns,
  target,
  onTargetChange,
  summary,
  eda,
  loading,
  error,
}: SummaryTabProps) {
  const [featureKey, setFeatureKey] = useState(0);
  const targetCandidates = columns.filter((c) => c.semantic_type === "numeric" && !c.is_id_like);

  const missingColumns = eda
    ? Object.entries(eda.missing_values.per_column)
        .filter(([, v]) => v.n_missing > 0)
        .sort((a, b) => b[1].missing_ratio - a[1].missing_ratio)
    : [];

  const outlierColumns = eda
    ? Object.entries(eda.outliers)
        .filter(([, v]) => v.n_outliers > 0)
        .sort((a, b) => b[1].outlier_ratio - a[1].outlier_ratio)
        .slice(0, 10)
    : [];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <label className="text-sm font-medium text-slate-600 dark:text-slate-300" htmlFor="target-select">
          예측 대상(Target) 컬럼
        </label>
        <select
          id="target-select"
          value={target ?? ""}
          onChange={(e) => {
            onTargetChange(e.target.value || null);
            setFeatureKey((k) => k + 1);
          }}
          className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
        >
          <option value="">선택 안 함</option>
          {targetCandidates.map((c) => (
            <option key={c.name} value={c.name}>
              {c.name}
            </option>
          ))}
        </select>
        {loading && <span className="text-sm text-slate-400">분석 중...</span>}
        {error && <span className="text-sm text-red-500">{error}</span>}
      </div>

      <AiInsightPanel
        title="AI Executive Summary"
        buttonLabel="요약 생성"
        onGenerate={async () => {
          const res = await api.getAiSummary(datasetId, target);
          return res.markdown;
        }}
      />

      {summary && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          <StatCard label="전체 행" value={summary.n_rows} icon="📊" />
          <StatCard label="전체 열" value={summary.n_columns} icon="📋" />
          <StatCard label="메모리 사용량" value={formatBytes(summary.memory_usage_bytes)} icon="💾" />
          <StatCard label="결측치 합계" value={summary.n_missing_total} icon="🕳️" />
          <StatCard label="중복 행" value={summary.n_duplicate_rows} icon="🧬" />
          <StatCard label="수치형 변수" value={summary.n_numeric_columns} icon="🔢" />
          <StatCard label="범주형 변수" value={summary.n_categorical_columns} icon="🏷️" />
          <StatCard label="이진 변수" value={summary.n_binary_columns} icon="⚡" />
          <StatCard label="ID성 변수" value={summary.n_id_like_columns} icon="🆔" />
          <StatCard label="고카디널리티 변수" value={summary.n_high_cardinality_columns} icon="🌐" />
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Section title="결측치 (Missing Values)">
          {missingColumns.length === 0 ? (
            <p className="text-sm text-slate-400">결측치가 없습니다.</p>
          ) : (
            <ul className="space-y-2">
              {missingColumns.map(([name, v]) => (
                <li key={name}>
                  <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400">
                    <span>{name}</span>
                    <span>{(v.missing_ratio * 100).toFixed(1)}%</span>
                  </div>
                  <div className="mt-1 h-1.5 w-full rounded-full bg-slate-100 dark:bg-slate-800">
                    <div
                      className="h-1.5 rounded-full bg-amber-500"
                      style={{ width: `${Math.min(100, v.missing_ratio * 100)}%` }}
                    />
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Section>

        <Section title="이상치 (Outliers, IQR 기준 상위 컬럼)">
          {outlierColumns.length === 0 ? (
            <p className="text-sm text-slate-400">뚜렷한 이상치가 없습니다.</p>
          ) : (
            <ul className="space-y-2">
              {outlierColumns.map(([name, v]) => (
                <li key={name} className="flex items-center justify-between text-sm">
                  <span className="text-slate-600 dark:text-slate-300">{name}</span>
                  <span className="text-slate-400 dark:text-slate-500">
                    {v.n_outliers}건 ({(v.outlier_ratio * 100).toFixed(1)}%)
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Section>
      </div>

      {eda?.feature_importance && (
        <Section
          title={`Feature Importance (target: ${eda.feature_importance.target}, ${eda.feature_importance.task_type})`}
        >
          <ul className="mb-4 space-y-2">
            {eda.feature_importance.features.slice(0, 10).map((f) => (
              <li key={f.name}>
                <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400">
                  <span>{f.name}</span>
                  <span>{(f.importance * 100).toFixed(1)}%</span>
                </div>
                <div className="mt-1 h-1.5 w-full rounded-full bg-slate-100 dark:bg-slate-800">
                  <div
                    className="h-1.5 rounded-full bg-indigo-500"
                    style={{ width: `${Math.min(100, f.importance * 100)}%` }}
                  />
                </div>
              </li>
            ))}
          </ul>
          <AiInsightPanel
            key={featureKey}
            title="AI Feature Interpretation"
            buttonLabel="피처 해석 생성"
            disabled={!target}
            disabledHint="Feature 해석을 쓰려면 Target 컬럼을 선택하세요."
            onGenerate={async () => {
              const res = await api.getAiFeatures(datasetId, target!);
              return res.markdown;
            }}
          />
        </Section>
      )}
    </div>
  );
}
