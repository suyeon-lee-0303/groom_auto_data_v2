import { useState } from "react";
import { DataSourceMenu } from "./DataSourceMenu";

interface HeaderProps {
  filename: string | null;
  storageBytes: number | null;
  theme: "light" | "dark";
  onToggleTheme: () => void;
  onClear: () => void;
  onUpload: (file: File) => void;
  onSelectSample: (sampleId: string) => void;
  busy: boolean;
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

const LANGUAGES = [
  { code: "ko", flag: "🇰🇷" },
  { code: "en", flag: "🇺🇸" },
  { code: "ja", flag: "🇯🇵" },
];

export function Header({
  filename,
  storageBytes,
  theme,
  onToggleTheme,
  onClear,
  onUpload,
  onSelectSample,
  busy,
}: HeaderProps) {
  const [language, setLanguage] = useState("ko");

  return (
    <header className="border-b border-slate-200 bg-white/80 px-6 py-4 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-slate-900 dark:text-white">AI Data Insight Agent</h1>
          <p className="mt-0.5 text-sm text-slate-500 dark:text-slate-400">
            현재 데이터: {filename ?? "선택된 데이터 없음"}
            {storageBytes !== null && <span className="ml-2">저장 용량: {formatBytes(storageBytes)}</span>}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
            title="매거진 (준비 중)"
          >
            매거진
          </button>

          <div className="flex overflow-hidden rounded-lg border border-slate-200 dark:border-slate-700">
            {LANGUAGES.map((lang) => (
              <button
                key={lang.code}
                type="button"
                title="다국어 지원 예정"
                onClick={() => setLanguage(lang.code)}
                className={`px-2.5 py-2 text-base transition ${
                  language === lang.code
                    ? "bg-slate-100 dark:bg-slate-800"
                    : "bg-white hover:bg-slate-50 dark:bg-slate-950 dark:hover:bg-slate-800"
                }`}
              >
                {lang.flag}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={onToggleTheme}
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm hover:bg-slate-50 dark:border-slate-700 dark:hover:bg-slate-800"
            title="테마 전환"
          >
            {theme === "dark" ? "🌙" : "☀️"}
          </button>

          <button
            type="button"
            onClick={onClear}
            className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-100 dark:border-red-900 dark:bg-red-950 dark:text-red-400 dark:hover:bg-red-900"
          >
            로컬 스토리지 비우기
          </button>

          <DataSourceMenu onUpload={onUpload} onSelectSample={onSelectSample} busy={busy} />
        </div>
      </div>
    </header>
  );
}
