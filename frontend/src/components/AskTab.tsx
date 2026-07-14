export function AskTab() {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-dashed border-slate-300 bg-white py-20 text-center dark:border-slate-700 dark:bg-slate-900">
      <span className="text-4xl" aria-hidden>
        💬
      </span>
      <h3 className="text-base font-semibold text-slate-700 dark:text-slate-200">
        AI에게 데이터에 대해 질문하기
      </h3>
      <p className="max-w-md text-sm text-slate-400">
        자연어 질의 및 AI 인사이트 채팅은 LLM 연동 이후 제공될 예정입니다. 준비 중이에요.
      </p>
    </div>
  );
}
