"""Pydantic response models for the parts of the API with a fixed shape.

The EDA and visualization endpoints return dynamically-keyed dicts (one entry
per column, whose names are unknown ahead of time) and are intentionally left
as plain dicts rather than being forced into a rigid schema.
"""
from __future__ import annotations

from pydantic import BaseModel

from app.services.schema_analyzer import SchemaAnalysis


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    semantic_type: str
    is_binary: bool
    is_id_like: bool
    is_high_cardinality: bool
    n_unique: int
    n_missing: int
    missing_ratio: float


class UploadResponse(BaseModel):
    dataset_id: str
    filename: str
    n_rows: int
    n_columns: int
    columns: list[ColumnInfo]


class DatasetSummaryResponse(BaseModel):
    dataset_id: str
    filename: str
    n_rows: int
    n_columns: int
    memory_usage_bytes: int
    dtype_counts: dict[str, int]
    n_missing_total: int
    n_duplicate_rows: int
    n_numeric_columns: int
    n_categorical_columns: int
    n_binary_columns: int
    n_id_like_columns: int
    n_high_cardinality_columns: int


class AiInsightResponse(BaseModel):
    dataset_id: str
    markdown: str
    model: str | None = None


class AiChartRequest(BaseModel):
    chart_type: str
    columns: list[str] = []
    title: str | None = None
    target: str | None = None


class AiChatTurn(BaseModel):
    role: str
    content: str


class AiAskRequest(BaseModel):
    question: str
    target: str | None = None
    history: list[AiChatTurn] = []


def column_infos(schema: SchemaAnalysis) -> list[ColumnInfo]:
    return [
        ColumnInfo(
            name=c.name,
            dtype=c.dtype,
            semantic_type=c.semantic_type,
            is_binary=c.is_binary,
            is_id_like=c.is_id_like,
            is_high_cardinality=c.is_high_cardinality,
            n_unique=c.n_unique,
            n_missing=c.n_missing,
            missing_ratio=c.missing_ratio,
        )
        for c in schema.columns
    ]
