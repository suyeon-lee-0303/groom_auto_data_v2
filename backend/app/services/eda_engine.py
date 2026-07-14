"""Automatic EDA engine: missing values, outliers, distribution, correlation,
category frequency and (optional) ML-based feature importance.

All functions operate on an arbitrary DataFrame + its SchemaAnalysis, with no
column names hardcoded to any specific dataset.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

from app.services.schema_analyzer import SchemaAnalysis

DEFAULT_HISTOGRAM_BINS = 30
DEFAULT_CATEGORY_TOP_N = 10
CLASSIFICATION_MAX_UNIQUE = 20


def missing_value_analysis(df: pd.DataFrame, schema: SchemaAnalysis) -> dict:
    n_rows = len(df)
    per_column = {
        col.name: {
            "n_missing": col.n_missing,
            "missing_ratio": col.missing_ratio,
        }
        for col in schema.columns
    }
    # Boolean matrix (row-major) for a missing-value heatmap; capped for payload size.
    matrix_df = df.isna()
    max_rows_in_matrix = 500
    if n_rows > max_rows_in_matrix:
        matrix_df = matrix_df.iloc[:max_rows_in_matrix]
    return {
        "per_column": per_column,
        "has_missing": any(col.n_missing > 0 for col in schema.columns),
        "matrix": {
            "columns": list(df.columns),
            "values": matrix_df.astype(int).values.tolist(),
            "n_rows_shown": len(matrix_df),
            "n_rows_total": n_rows,
        },
    }


def outlier_analysis(df: pd.DataFrame, schema: SchemaAnalysis) -> dict:
    result = {}
    for name in schema.numeric_columns():
        series = df[name].dropna()
        if series.empty:
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        median = series.median()
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = series[(series < lower) | (series > upper)]
        max_outliers_returned = 200
        result[name] = {
            "q1": float(q1),
            "median": float(median),
            "q3": float(q3),
            "iqr": float(iqr),
            "lower_bound": float(lower),
            "upper_bound": float(upper),
            "min": float(series.min()),
            "max": float(series.max()),
            "n_outliers": int(len(outliers)),
            "outlier_ratio": len(outliers) / len(series),
            "outlier_values": outliers.head(max_outliers_returned).tolist(),
        }
    return result


def distribution_analysis(
    df: pd.DataFrame, schema: SchemaAnalysis, bins: int = DEFAULT_HISTOGRAM_BINS
) -> dict:
    result = {}
    for name in schema.numeric_columns():
        series = df[name].dropna()
        if series.empty:
            continue
        counts, bin_edges = np.histogram(series, bins=bins)
        result[name] = {
            "mean": float(series.mean()),
            "std": float(series.std()) if len(series) > 1 else 0.0,
            "min": float(series.min()),
            "max": float(series.max()),
            "skew": float(series.skew()) if len(series) > 2 else 0.0,
            "kurtosis": float(series.kurt()) if len(series) > 3 else 0.0,
            "histogram": {
                "counts": counts.tolist(),
                "bin_edges": bin_edges.tolist(),
            },
        }
    return result


def correlation_analysis(df: pd.DataFrame, schema: SchemaAnalysis) -> dict | None:
    numeric_cols = schema.numeric_columns()
    if len(numeric_cols) < 2:
        return None
    subset = df[numeric_cols]
    pearson = subset.corr(method="pearson")
    spearman = subset.corr(method="spearman")
    return {
        "columns": numeric_cols,
        "pearson": pearson.replace({np.nan: None}).values.tolist(),
        "spearman": spearman.replace({np.nan: None}).values.tolist(),
    }


def category_analysis(
    df: pd.DataFrame, schema: SchemaAnalysis, top_n: int = DEFAULT_CATEGORY_TOP_N
) -> dict:
    result = {}
    for name in schema.categorical_columns():
        value_counts = df[name].value_counts(dropna=True)
        top = value_counts.head(top_n)
        other_count = int(value_counts.iloc[top_n:].sum())
        categories = [str(v) for v in top.index.tolist()]
        counts = [int(v) for v in top.values.tolist()]
        if other_count > 0:
            categories.append("기타")
            counts.append(other_count)
        result[name] = {
            "categories": categories,
            "counts": counts,
            "n_unique": int(value_counts.shape[0]),
        }
    return result


def _prepare_feature_matrix(
    df: pd.DataFrame, schema: SchemaAnalysis, target: str
) -> tuple[pd.DataFrame, list[str]]:
    feature_cols = [
        c.name
        for c in schema.columns
        if c.name != target and not c.is_id_like and c.semantic_type in ("numeric", "categorical")
    ]
    X = df[feature_cols].copy()
    for col in feature_cols:
        profile = schema.by_name(col)
        if profile.semantic_type == "numeric":
            X[col] = X[col].fillna(X[col].median())
        else:
            X[col] = X[col].fillna("missing").astype(str)
            X[col] = LabelEncoder().fit_transform(X[col])
    return X, feature_cols


def feature_importance_analysis(
    df: pd.DataFrame, schema: SchemaAnalysis, target: str
) -> dict:
    """RandomForest-based feature importance (spec section 3: Feature Importance)."""
    if target not in df.columns:
        raise KeyError(f"target 컬럼을 찾을 수 없습니다: {target}")

    valid_rows = df[target].notna()
    X_full, feature_cols = _prepare_feature_matrix(df.loc[valid_rows], schema, target)
    y = df.loc[valid_rows, target]

    target_profile = schema.by_name(target)
    is_regression = target_profile.semantic_type == "numeric" and (
        target_profile.n_unique > CLASSIFICATION_MAX_UNIQUE
    )

    if is_regression:
        model = RandomForestRegressor(n_estimators=200, max_depth=10, random_state=0, n_jobs=-1)
        task_type = "regression"
    else:
        y = LabelEncoder().fit_transform(y.astype(str))
        model = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=0, n_jobs=-1)
        task_type = "classification"

    model.fit(X_full, y)
    importances = model.feature_importances_
    ranked = sorted(zip(feature_cols, importances), key=lambda p: p[1], reverse=True)
    return {
        "task_type": task_type,
        "target": target,
        "features": [{"name": name, "importance": float(imp)} for name, imp in ranked],
    }


def run_eda(df: pd.DataFrame, schema: SchemaAnalysis, target: str | None = None) -> dict:
    """Assemble the full Automatic EDA result (spec section 3)."""
    result = {
        "missing_values": missing_value_analysis(df, schema),
        "outliers": outlier_analysis(df, schema),
        "distribution": distribution_analysis(df, schema),
        "correlation": correlation_analysis(df, schema),
        "categories": category_analysis(df, schema),
        "feature_importance": None,
    }
    if target:
        result["feature_importance"] = feature_importance_analysis(df, schema, target)
    return result
