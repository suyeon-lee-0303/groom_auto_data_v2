import { useState } from "react";
import { ApiError } from "../api/types";

interface AiInsightPanelProps {
  title: string;
  buttonLabel?: string;
  disabled?: boolean;
  disabledHint?: string;
  onGenerate: () => Promise<string>;
}

/** Lightweight markdown-ish renderer: headings, bullets, paragraphs. */
function SimpleMarkdown({ text }: { text: string }) {
  const blocks = text.split(/\n\n+/);
  return (
    <div className="space-y-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
      {blocks.map((block, i) => {
        const lines = block.split("\n");
        const first = lines[0] ?? "";
        if (first.startsWith("### ")) {
          return (
            <div key={i}>
              <h5 className="font-semibold text-slate-700 dark:text-slate-200">{first.slice(4)}</h5>
              {lines.slice(1).map((l, j) => (
                <p key={j}>{l.replace(/^[-*]\s+/, "• ")}</p>
              ))}
            </div>
          );
        }
        if (first.startsWith("## ")) {
          return (
            <div key={i}>
              <h4 className="text-sm font-semibold text-slate-800 dark:text-slate-100">{first.slice(3)}</h4>
              {lines.slice(1).map((l, j) => (
                <p key={j}>{l.replace(/^[-*]\s+/, "• ")}</p>
              ))}
            </div>
          );
        }
        if (first.startsWith("# ")) {
          return (
            <div key={i}>
              <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100">{first.slice(2)}</h3>
              {lines.slice(1).map((l, j) => (
                <p key={j}>{l.replace(/^[-*]\s+/, "• ")}</p>
              ))}
            </div>
          );
        }
        return (
          <div key={i}>
            {lines.map((l, j) => (
              <p key={j}>{l.replace(/^[-*]\s+/, "• ")}</p>
            ))}
          </div>
        );
      })}
    </div>
  );
}

export function AiInsightPanel({
  title,
  buttonLabel = "AI 해석 생성",
  disabled = false,
  disabledHint,
  onGenerate,
}: AiInsightPanelProps) {
  const [markdown, setMarkdown] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleGenerate() {
    setLoading(true);
    setError(null);
    try {
      const text = await onGenerate();
      setMarkdown(text);
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : "AI 요청에 실패했습니다.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="rounded-xl border border-indigo-200 bg-indigo-50/40 p-5 dark:border-indigo-900/60 dark:bg-indigo-950/30">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-indigo-800 dark:text-indigo-200">{title}</h3>
        <button
          type="button"
          onClick={handleGenerate}
          disabled={disabled || loading}
          className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? "생성 중..." : buttonLabel}
        </button>
      </div>
      {disabled && disabledHint && !markdown && (
        <p className="text-xs text-slate-400">{disabledHint}</p>
      )}
      {error && <p className="text-sm text-red-500">{error}</p>}
      {markdown && <SimpleMarkdown text={markdown} />}
      {!markdown && !error && !disabled && !loading && (
        <p className="text-xs text-slate-400">버튼을 누르면 OpenAI가 이 데이터 기준으로 해석을 생성합니다.</p>
      )}
    </section>
  );
}
