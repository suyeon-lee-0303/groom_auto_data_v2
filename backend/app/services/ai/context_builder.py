"""Build compact JSON-serializable context for OpenAI prompts (no full DF)."""
from __future__ import annotations

from typing import Any, Optional

import pandas as pd

from app.services import eda_engine, schema_analyzer
from app.services.schema_analyzer import SchemaAnalysis

TOP_MISSING = 10
TOP_OUTLIERS = 10
TOP_FEATURES = 15
TOP_CORR_PAIRS = 10
TOP_CATEGORIES = 5
DIST_SAMPLE_COLS = 8


def _top_correlation_pairs(corr: dict | None, method: str = "pearson", top_n: int = TOP_CORR_PAIRS) -> list[dict]:
    if not corr:
        return []
    columns = corr["columns"]
    matrix = corr.get(method) or []
    pairs: list[tuple[float, str, str, float]] = []
    for i, col_i in enumerate(columns):
        row = matrix[i] if i < len(matrix) else []
        for j, col_j in enumerate(columns):
            if j <= i:
                continue
            val = row[j] if j < len(row) else None
            if val is None:
                continue
            pairs.append((abs(float(val)), col_i, col_j, float(val)))
    pairs.sort(key=lambda p: p[0], reverse=True)
    return [
        {"column_a": a, "column_b": b, "correlation": r, "method": method}
        for _, a, b, r in pairs[:top_n]
    ]


def _slice_missing(eda: dict) -> list[dict]:
    per = eda["missing_values"]["per_column"]
    ranked = sorted(per.items(), key=lambda kv: kv[1]["missing_ratio"], reverse=True)
    return [
        {"column": name, "n_missing": v["n_missing"], "missing_ratio": v["missing_ratio"]}
        for name, v in ranked[:TOP_MISSING]
        if v["n_missing"] > 0
    ]


def _slice_outliers(eda: dict) -> list[dict]:
    ranked = sorted(
        eda["outliers"].items(),
        key=lambda kv: kv[1]["outlier_ratio"],
        reverse=True,
    )
    return [
        {
            "column": name,
            "n_outliers": v["n_outliers"],
            "outlier_ratio": v["outlier_ratio"],
            "lower_bound": v["lower_bound"],
            "upper_bound": v["upper_bound"],
        }
        for name, v in ranked[:TOP_OUTLIERS]
        if v["n_outliers"] > 0
    ]


def _slice_distribution(eda: dict) -> dict[str, dict]:
    items = list(eda["distribution"].items())[:DIST_SAMPLE_COLS]
    return {
        name: {
            "mean": v["mean"],
            "std": v["std"],
            "min": v["min"],
            "max": v["max"],
            "skew": v["skew"],
            "kurtosis": v["kurtosis"],
        }
        for name, v in items
    }


def _slice_categories(eda: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i, (name, v) in enumerate(eda["categories"].items()):
        if i >= TOP_CATEGORIES:
            break
        out[name] = {
            "n_unique": v["n_unique"],
            "top_categories": list(zip(v["categories"][:5], v["counts"][:5])),
        }
    return out


def _slice_feature_importance(eda: dict) -> dict | None:
    fi = eda.get("feature_importance")
    if not fi:
        return None
    return {
        "task_type": fi["task_type"],
        "target": fi["target"],
        "features": fi["features"][:TOP_FEATURES],
    }


def _column_profiles(schema: SchemaAnalysis) -> list[dict]:
    return [
        {
            "name": c.name,
            "dtype": c.dtype,
            "semantic_type": c.semantic_type,
            "is_binary": c.is_binary,
            "is_id_like": c.is_id_like,
            "is_high_cardinality": c.is_high_cardinality,
            "n_unique": c.n_unique,
            "n_missing": c.n_missing,
            "missing_ratio": c.missing_ratio,
        }
        for c in schema.columns
    ]


def build_dataset_context(
    df: pd.DataFrame,
    filename: str,
    target: Optional[str] = None,
    *,
    include_feature_importance: bool = True,
) -> dict[str, Any]:
    """Assemble a compact context dict suitable for prompt injection."""
    schema = schema_analyzer.analyze_schema(df)
    summary = schema_analyzer.build_dataset_summary(df, schema)
    eda_target = target if include_feature_importance else None
    # Always run full EDA; skip FI when not needed for token/latency savings
    if include_feature_importance and target:
        eda = eda_engine.run_eda(df, schema, target=target)
    else:
        eda = eda_engine.run_eda(df, schema, target=None)

    return {
        "filename": filename,
        "target": target,
        "summary": summary,
        "columns": _column_profiles(schema),
        "missing_top": _slice_missing(eda),
        "outliers_top": _slice_outliers(eda),
        "distribution_sample": _slice_distribution(eda),
        "correlation_top_pairs": _top_correlation_pairs(eda.get("correlation")),
        "categories_sample": _slice_categories(eda),
        "feature_importance": _slice_feature_importance(eda),
    }


def chart_related_stats(context: dict[str, Any], chart_type: str, columns: list[str]) -> dict[str, Any]:
    """Pick stats relevant to a chart for interpretation prompts."""
    relevant: dict[str, Any] = {"chart_type": chart_type, "columns": columns}
    dist = context.get("distribution_sample") or {}
    cats = context.get("categories_sample") or {}
    outliers = {o["column"]: o for o in context.get("outliers_top") or []}
    missing = {m["column"]: m for m in context.get("missing_top") or []}

    for col in columns:
        if col in dist:
            relevant.setdefault("distribution", {})[col] = dist[col]
        if col in cats:
            relevant.setdefault("categories", {})[col] = cats[col]
        if col in outliers:
            relevant.setdefault("outliers", {})[col] = outliers[col]
        if col in missing:
            relevant.setdefault("missing", {})[col] = missing[col]

    if chart_type == "correlation_heatmap":
        relevant["correlation_top_pairs"] = context.get("correlation_top_pairs")
    if chart_type == "missing_value_matrix":
        relevant["missing_top"] = context.get("missing_top")
    return relevant
