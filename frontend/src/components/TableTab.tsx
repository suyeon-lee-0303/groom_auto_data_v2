import { useEffect, useMemo, useState } from "react";
import * as api from "../api/client";
import type { ColumnInfo, RowsResponse } from "../api/types";
import { StatCard } from "./StatCard";

interface TableTabProps {
  datasetId: string;
  columns: ColumnInfo[];
}

const PAGE_SIZE = 20;

function typeTag(column: ColumnInfo): string {
  if (column.semantic_type === "numeric") return "number";
  if (column.semantic_type === "datetime") return "date";
  return "text";
}

export function TableTab({ datasetId, columns }: TableTabProps) {
  const [visibleColumns, setVisibleColumns] = useState<Set<string>>(
    () => new Set(columns.map((c) => c.name)),
  );
  const [page, setPage] = useState(1);
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [data, setData] = useState<RowsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setVisibleColumns(new Set(columns.map((c) => c.name)));
  }, [columns]);

  useEffect(() => {
    setPage(1);
  }, [search, datasetId]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getDatasetRows(datasetId, { page, pageSize: PAGE_SIZE, search: search || undefined })
      .then((res) => {
        if (!cancelled) setData(res);
      })
      .catch(() => {
        if (!cancelled) setError("데이터를 불러오지 못했습니다.");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [datasetId, page, search]);

  const orderedVisibleColumns = useMemo(
    () => columns.filter((c) => visibleColumns.has(c.name)),
    [columns, visibleColumns],
  );

  function toggleColumn(name: string) {
    setVisibleColumns((prev) => {
      const next = new Set(prev);
      if (next.has(name)) next.delete(name);
      else next.add(name);
      return next;
    });
  }

  return (
    <div className="flex flex-col gap-4 lg:flex-row">
      <aside className="w-full shrink-0 rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900 lg:w-64">
        <h3 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-200">컬럼 선택</h3>
        <ul className="max-h-[28rem] space-y-2 overflow-y-auto pr-1">
          {columns.map((col) => (
            <li key={col.name} className="flex items-center justify-between gap-2">
              <label className="flex min-w-0 items-center gap-2 text-sm text-slate-700 dark:text-slate-300">
                <input
                  type="checkbox"
                  checked={visibleColumns.has(col.name)}
                  onChange={() => toggleColumn(col.name)}
                  className="shrink-0 accent-slate-900 dark:accent-slate-100"
                />
                <span className="truncate" title={col.name}>
                  {col.name}
                </span>
              </label>
              <span className="shrink-0 rounded bg-slate-100 px-1.5 py-0.5 text-xs text-slate-500 dark:bg-slate-800 dark:text-slate-400">
                {typeTag(col)}
              </span>
            </li>
          ))}
        </ul>
      </aside>

      <div className="min-w-0 flex-1 space-y-4">
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <StatCard label="전체 행" value={data?.n_rows_total ?? "-"} icon="📊" />
          <StatCard label="전체 열" value={columns.length} icon="📋" />
          <StatCard label="필터된 행" value={data?.n_rows_filtered ?? "-"} icon="🔍" />
          <StatCard label="현재 페이지" value={data ? `${data.page} / ${data.n_pages}` : "-"} icon="📄" />
        </div>

        <input
          type="text"
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") setSearch(searchInput);
          }}
          onBlur={() => setSearch(searchInput)}
          placeholder="검색..."
          className="w-full rounded-lg border border-slate-200 px-4 py-2 text-sm focus:border-slate-400 focus:outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
        />

        {error && <p className="text-sm text-red-500">{error}</p>}

        <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-700">
          <table className="min-w-full divide-y divide-slate-200 text-sm dark:divide-slate-700">
            <thead className="bg-slate-50 dark:bg-slate-800">
              <tr>
                {orderedVisibleColumns.map((col) => (
                  <th
                    key={col.name}
                    className="whitespace-nowrap px-4 py-2 text-left font-semibold text-slate-600 dark:text-slate-300"
                  >
                    {col.name.toUpperCase()}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {data?.rows.map((row, i) => (
                <tr key={i} className="hover:bg-slate-50 dark:hover:bg-slate-800/60">
                  {orderedVisibleColumns.map((col) => (
                    <td key={col.name} className="whitespace-nowrap px-4 py-2 text-slate-700 dark:text-slate-300">
                      {row[col.name] === null || row[col.name] === undefined ? (
                        <span className="text-slate-300 dark:text-slate-600">–</span>
                      ) : (
                        String(row[col.name])
                      )}
                    </td>
                  ))}
                </tr>
              ))}
              {!loading && data?.rows.length === 0 && (
                <tr>
                  <td colSpan={orderedVisibleColumns.length} className="px-4 py-8 text-center text-slate-400">
                    검색 결과가 없습니다.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
          {loading && <p className="p-4 text-center text-sm text-slate-400">불러오는 중...</p>}
        </div>

        {data && data.n_pages > 1 && (
          <div className="flex items-center justify-center gap-3">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm disabled:opacity-40 dark:border-slate-700"
            >
              이전
            </button>
            <span className="text-sm text-slate-500 dark:text-slate-400">
              {data.page} / {data.n_pages}
            </span>
            <button
              type="button"
              disabled={page >= data.n_pages}
              onClick={() => setPage((p) => Math.min(data.n_pages, p + 1))}
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm disabled:opacity-40 dark:border-slate-700"
            >
              다음
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
