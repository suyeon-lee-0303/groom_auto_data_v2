export type TabKey = "table" | "summary" | "chart" | "ask";

const TABS: { key: TabKey; label: string; icon: string }[] = [
  { key: "table", label: "테이블", icon: "📊" },
  { key: "summary", label: "요약", icon: "💡" },
  { key: "chart", label: "차트", icon: "📈" },
  { key: "ask", label: "질문하기", icon: "💬" },
];

interface TabsProps {
  active: TabKey;
  onChange: (key: TabKey) => void;
}

export function Tabs({ active, onChange }: TabsProps) {
  return (
    <nav className="flex gap-1 border-b border-slate-200 dark:border-slate-800">
      {TABS.map((tab) => (
        <button
          key={tab.key}
          type="button"
          onClick={() => onChange(tab.key)}
          className={`flex items-center gap-1.5 border-b-2 px-4 py-2.5 text-sm font-medium transition ${
            active === tab.key
              ? "border-slate-900 text-slate-900 dark:border-white dark:text-white"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
          }`}
        >
          <span aria-hidden>{tab.icon}</span>
          {tab.label}
        </button>
      ))}
    </nav>
  );
}
