"""Paginated, searchable row access for the Table tab of the UI."""
from __future__ import annotations

import math
from typing import Optional

import pandas as pd

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 200


def get_dataset_rows(
    df: pd.DataFrame,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
    search: Optional[str] = None,
) -> dict:
    page = max(1, page)
    page_size = min(max(1, page_size), MAX_PAGE_SIZE)

    if search:
        mask = df.astype(str).apply(
            lambda col: col.str.contains(search, case=False, na=False, regex=False)
        ).any(axis=1)
        filtered = df[mask]
    else:
        filtered = df

    n_rows_total = len(df)
    n_rows_filtered = len(filtered)
    n_pages = max(1, math.ceil(n_rows_filtered / page_size))
    page = min(page, n_pages)

    start = (page - 1) * page_size
    end = start + page_size
    page_df = filtered.iloc[start:end]
    safe_df = page_df.astype(object).where(pd.notnull(page_df), None)

    return {
        "rows": safe_df.to_dict(orient="records"),
        "n_rows_total": n_rows_total,
        "n_rows_filtered": n_rows_filtered,
        "page": page,
        "page_size": page_size,
        "n_pages": n_pages,
    }
