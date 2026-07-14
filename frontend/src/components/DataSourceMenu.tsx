import { useEffect, useRef, useState } from "react";
import * as api from "../api/client";
import type { SampleDatasetInfo } from "../api/types";

interface DataSourceMenuProps {
  onUpload: (file: File) => void;
  onSelectSample: (sampleId: string) => void;
  busy: boolean;
}

export function DataSourceMenu({ onUpload, onSelectSample, busy }: DataSourceMenuProps) {
  const [open, setOpen] = useState(false);
  const [samples, setSamples] = useState<SampleDatasetInfo[] | null>(null);
  const [samplesError, setSamplesError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open || samples !== null) return;
    api
      .listSampleDatasets()
      .then(setSamples)
      .catch(() => setSamplesError("샘플 데이터 목록을 불러오지 못했습니다."));
  }, [open, samples]);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <div className="relative" ref={containerRef}>
      <button
        type="button"
        disabled={busy}
        onClick={() => setOpen((o) => !o)}
        className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-700 disabled:opacity-50 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-white"
      >
        {busy ? "불러오는 중..." : "새 파일 업로드"}
      </button>

      {open && (
        <div className="absolute right-0 z-20 mt-2 w-80 rounded-xl border border-slate-200 bg-white p-3 shadow-lg dark:border-slate-700 dark:bg-slate-900">
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="w-full rounded-lg border border-dashed border-slate-300 px-3 py-3 text-left text-sm text-slate-600 transition hover:border-slate-400 hover:bg-slate-50 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            📁 내 컴퓨터에서 CSV / TSV / XLSX 업로드
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,.tsv,.xlsx"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) onUpload(file);
              setOpen(false);
              e.target.value = "";
            }}
          />

          <div className="mt-3 border-t border-slate-100 pt-3 dark:border-slate-800">
            <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
              예제 데이터 선택
            </p>
            {samplesError && <p className="text-sm text-red-500">{samplesError}</p>}
            {!samplesError && samples === null && (
              <p className="text-sm text-slate-400">불러오는 중...</p>
            )}
            <ul className="space-y-1">
              {samples?.map((sample) => (
                <li key={sample.id}>
                  <button
                    type="button"
                    onClick={() => {
                      onSelectSample(sample.id);
                      setOpen(false);
                    }}
                    className="w-full rounded-lg px-3 py-2 text-left transition hover:bg-slate-50 dark:hover:bg-slate-800"
                  >
                    <p className="text-sm font-medium text-slate-800 dark:text-slate-100">
                      {sample.name}
                    </p>
                    <p className="mt-0.5 line-clamp-2 text-xs text-slate-500 dark:text-slate-400">
                      {sample.description}
                    </p>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
