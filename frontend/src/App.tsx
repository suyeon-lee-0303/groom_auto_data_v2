import { lazy, Suspense, useState } from "react";
import { AskTab } from "./components/AskTab";
import { DataSourceMenu } from "./components/DataSourceMenu";
import { Header } from "./components/Header";
import { SummaryTab } from "./components/SummaryTab";
import { Tabs, type TabKey } from "./components/Tabs";
import { TableTab } from "./components/TableTab";
import { useDarkMode } from "./hooks/useDarkMode";
import { useDataset } from "./hooks/useDataset";

const ChartsTab = lazy(() => import("./components/ChartsTab").then((m) => ({ default: m.ChartsTab })));

function EmptyState({
  onUpload,
  onSelectSample,
  busy,
  error,
}: {
  onUpload: (file: File) => void;
  onSelectSample: (sampleId: string) => void;
  busy: boolean;
  error: string | null;
}) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-6 px-6 py-24 text-center">
      <span className="text-5xl" aria-hidden>
        🧠
      </span>
      <div>
        <h2 className="text-lg font-semibold text-slate-800 dark:text-slate-100">
          분석할 데이터를 선택해주세요
        </h2>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          CSV/TSV/XLSX 파일을 업로드하거나 예제 데이터를 선택하면 자동으로 EDA와 시각화가 생성됩니다.
        </p>
      </div>
      {error && <p className="text-sm text-red-500">{error}</p>}
      <DataSourceMenu onUpload={onUpload} onSelectSample={onSelectSample} busy={busy} />
    </div>
  );
}

export default function App() {
  const { theme, toggle } = useDarkMode();
  const { state, loadFromUpload, loadFromSample, setTarget, clearDataset } = useDataset();
  const [activeTab, setActiveTab] = useState<TabKey>("table");

  const hasDataset = state.datasetId !== null;
  const busy = state.loadingSource !== null;

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 dark:bg-slate-950">
      <Header
        filename={state.filename}
        storageBytes={state.summary?.memory_usage_bytes ?? null}
        theme={theme}
        onToggleTheme={toggle}
        onClear={clearDataset}
        onUpload={loadFromUpload}
        onSelectSample={loadFromSample}
        busy={busy}
      />

      {!hasDataset ? (
        <EmptyState
          onUpload={loadFromUpload}
          onSelectSample={loadFromSample}
          busy={busy}
          error={state.loadError}
        />
      ) : (
        <main className="mx-auto w-full max-w-7xl flex-1 px-6 py-6">
          <Tabs active={activeTab} onChange={setActiveTab} />
          <div className="mt-5">
            {activeTab === "table" && state.datasetId && (
              <TableTab datasetId={state.datasetId} columns={state.columns} />
            )}
            {activeTab === "summary" && state.datasetId && (
              <SummaryTab
                datasetId={state.datasetId}
                columns={state.columns}
                target={state.target}
                onTargetChange={setTarget}
                summary={state.summary}
                eda={state.eda}
                loading={state.analysisLoading}
                error={state.analysisError}
              />
            )}
            {activeTab === "chart" && state.datasetId && (
              <Suspense fallback={<p className="text-sm text-slate-400">차트 모듈을 불러오는 중...</p>}>
                <ChartsTab
                  datasetId={state.datasetId}
                  target={state.target}
                  charts={state.charts}
                  loading={state.analysisLoading}
                  error={state.analysisError}
                />
              </Suspense>
            )}
            {activeTab === "ask" && state.datasetId && (
              <AskTab datasetId={state.datasetId} target={state.target} />
            )}
          </div>
        </main>
      )}
    </div>
  );
}
