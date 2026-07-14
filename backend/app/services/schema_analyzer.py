"""Schema Analyzer: generic column type/semantic classification and dataset summary."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

HIGH_CARDINALITY_RATIO_THRESHOLD = 0.5
HIGH_CARDINALITY_MIN_UNIQUE = 20


@dataclass
class ColumnProfile:
    name: str
    dtype: str
    semantic_type: str  # "numeric" | "categorical" | "datetime"
    n_unique: int
    n_missing: int
    missing_ratio: float
    is_binary: bool = False
    is_id_like: bool = False
    is_high_cardinality: bool = False


@dataclass
class SchemaAnalysis:
    columns: list[ColumnProfile] = field(default_factory=list)

    def by_name(self, name: str) -> ColumnProfile:
        for col in self.columns:
            if col.name == name:
                return col
        raise KeyError(name)

    def numeric_columns(self, *, exclude_id_like: bool = True) -> list[str]:
        return [
            c.name
            for c in self.columns
            if c.semantic_type == "numeric" and not (exclude_id_like and c.is_id_like)
        ]

    def categorical_columns(self) -> list[str]:
        return [c.name for c in self.columns if c.semantic_type == "categorical"]

    def binary_columns(self) -> list[str]:
        return [c.name for c in self.columns if c.is_binary]

    def id_like_columns(self) -> list[str]:
        return [c.name for c in self.columns if c.is_id_like]


def _is_id_like(series: pd.Series, n_rows: int) -> bool:
    if n_rows == 0:
        return False
    if series.is_unique and series.notna().all():
        numeric = pd.api.types.is_numeric_dtype(series)
        if numeric:
            return series.is_monotonic_increasing or series.is_monotonic_decreasing
        return True
    return False


def analyze_schema(df: pd.DataFrame) -> SchemaAnalysis:
    """Classify every column of an arbitrary DataFrame by semantic type."""
    n_rows = len(df)
    profiles: list[ColumnProfile] = []

    for name in df.columns:
        series = df[name]
        n_missing = int(series.isna().sum())
        n_unique = int(series.nunique(dropna=True))
        missing_ratio = (n_missing / n_rows) if n_rows else 0.0

        if pd.api.types.is_datetime64_any_dtype(series):
            semantic_type = "datetime"
        elif pd.api.types.is_bool_dtype(series):
            semantic_type = "categorical"
        elif pd.api.types.is_numeric_dtype(series):
            semantic_type = "numeric"
        else:
            semantic_type = "categorical"

        is_binary = semantic_type == "numeric" and n_unique == 2
        is_id_like = _is_id_like(series, n_rows)

        is_high_cardinality = False
        if semantic_type == "categorical" and n_rows:
            unique_ratio = n_unique / n_rows
            is_high_cardinality = (
                unique_ratio > HIGH_CARDINALITY_RATIO_THRESHOLD
                and n_unique >= HIGH_CARDINALITY_MIN_UNIQUE
            )

        profiles.append(
            ColumnProfile(
                name=name,
                dtype=str(series.dtype),
                semantic_type=semantic_type,
                n_unique=n_unique,
                n_missing=n_missing,
                missing_ratio=missing_ratio,
                is_binary=is_binary,
                is_id_like=is_id_like,
                is_high_cardinality=is_high_cardinality,
            )
        )

    return SchemaAnalysis(columns=profiles)


def build_dataset_summary(df: pd.DataFrame, schema: SchemaAnalysis) -> dict:
    """Dataset Summary per spec section 2: rows/cols/memory/dtypes/missing/duplicates/cardinality."""
    dtype_counts: dict[str, int] = {}
    for col in schema.columns:
        dtype_counts[col.dtype] = dtype_counts.get(col.dtype, 0) + 1

    return {
        "n_rows": len(df),
        "n_columns": len(df.columns),
        "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
        "dtype_counts": dtype_counts,
        "n_missing_total": int(df.isna().sum().sum()),
        "n_duplicate_rows": int(df.duplicated().sum()),
        "n_numeric_columns": len(schema.numeric_columns(exclude_id_like=False)),
        "n_categorical_columns": len(schema.categorical_columns()),
        "n_binary_columns": len(schema.binary_columns()),
        "n_id_like_columns": len(schema.id_like_columns()),
        "n_high_cardinality_columns": sum(1 for c in schema.columns if c.is_high_cardinality),
    }
