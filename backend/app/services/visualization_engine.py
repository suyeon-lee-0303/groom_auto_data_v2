"""Visualization Engine: builds Plotly figures for the automatic EDA visualizations
described in spec section 7 (Histogram, Box Plot, Correlation Heatmap, Missing
Value Matrix, Category Bar Chart, Scatter Plot, Pair Plot).

Figures are returned as plain JSON-serializable dicts (via Plotly's own JSON
encoder) so they can be sent straight to the frontend and rendered with
Plotly.js.
"""
from __future__ import annotations

import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

from app.services import eda_engine
from app.services.schema_analyzer import SchemaAnalysis

MAX_PAIRPLOT_COLUMNS = 5
MAX_SCATTER_POINTS = 2000


def _to_json_dict(fig: go.Figure) -> dict:
    """Convert a Plotly figure into a plain, JSON-safe dict (numpy-free)."""
    return json.loads(pio.to_json(fig))


def histogram_figure(df: pd.DataFrame, column: str, bins: int = 30) -> dict:
    fig = go.Figure(data=[go.Histogram(x=df[column].dropna(), nbinsx=bins)])
    fig.update_layout(
        title=f"{column} 분포 (Histogram)",
        xaxis_title=column,
        yaxis_title="count",
    )
    return _to_json_dict(fig)


def boxplot_figure(df: pd.DataFrame, column: str, stats: dict | None = None) -> dict:
    if stats is None:
        fig = go.Figure(data=[go.Box(y=df[column].dropna(), name=column)])
    else:
        fig = go.Figure(
            data=[
                go.Box(
                    q1=[stats["q1"]],
                    median=[stats["median"]],
                    q3=[stats["q3"]],
                    lowerfence=[max(stats["lower_bound"], stats["min"])],
                    upperfence=[min(stats["upper_bound"], stats["max"])],
                    y=[stats["outlier_values"]],
                    name=column,
                    boxpoints="all",
                    jitter=0.3,
                )
            ]
        )
    fig.update_layout(title=f"{column} 이상치 탐지 (Box Plot)", yaxis_title=column)
    return _to_json_dict(fig)


def correlation_heatmap_figure(correlation: dict, method: str = "pearson") -> dict:
    columns = correlation["columns"]
    matrix = correlation[method]
    fig = go.Figure(
        data=go.Heatmap(z=matrix, x=columns, y=columns, colorscale="RdBu", zmid=0)
    )
    fig.update_layout(title=f"상관관계 히트맵 ({method.title()})")
    return _to_json_dict(fig)


def missing_matrix_figure(missing: dict) -> dict:
    matrix = missing["matrix"]
    fig = go.Figure(
        data=go.Heatmap(
            z=matrix["values"],
            x=matrix["columns"],
            colorscale=[[0, "#f0f0f0"], [1, "#d62728"]],
            showscale=False,
        )
    )
    fig.update_layout(
        title="결측치 매트릭스 (Missing Value Matrix)",
        yaxis_title="row index",
    )
    return _to_json_dict(fig)


def category_bar_figure(df: pd.DataFrame, column: str, category_stats: dict) -> dict:
    fig = go.Figure(
        data=[go.Bar(x=category_stats["categories"], y=category_stats["counts"])]
    )
    fig.update_layout(
        title=f"{column} 카테고리 빈도 (Category Bar Chart)",
        xaxis_title=column,
        yaxis_title="count",
    )
    return _to_json_dict(fig)


def scatter_figure(df: pd.DataFrame, x: str, y: str) -> dict:
    plot_df = df[[x, y]].dropna()
    if len(plot_df) > MAX_SCATTER_POINTS:
        plot_df = plot_df.sample(MAX_SCATTER_POINTS, random_state=0)
    fig = go.Figure(data=[go.Scatter(x=plot_df[x], y=plot_df[y], mode="markers")])
    fig.update_layout(title=f"{x} vs {y} (Scatter Plot)", xaxis_title=x, yaxis_title=y)
    return _to_json_dict(fig)


def pairplot_figure(df: pd.DataFrame, columns: list[str]) -> dict:
    plot_df = df[columns].dropna()
    if len(plot_df) > MAX_SCATTER_POINTS:
        plot_df = plot_df.sample(MAX_SCATTER_POINTS, random_state=0)
    fig = px.scatter_matrix(plot_df, dimensions=columns, title="Pair Plot")
    return _to_json_dict(fig)


def _most_correlated_pair(correlation: dict) -> tuple[str, str] | None:
    columns = correlation["columns"]
    matrix = correlation["pearson"]
    best_pair, best_score = None, -1.0
    for i, col_i in enumerate(columns):
        for j, col_j in enumerate(columns):
            if j <= i:
                continue
            value = matrix[i][j]
            if value is None:
                continue
            score = abs(value)
            if score > best_score:
                best_score, best_pair = score, (col_i, col_j)
    return best_pair


def build_auto_visualizations(
    df: pd.DataFrame, schema: SchemaAnalysis, target: str | None = None
) -> list[dict]:
    """Curated 4-6 auto-generated visualizations, per spec section 7's conditions."""
    numeric_cols = schema.numeric_columns()
    categorical_cols = schema.categorical_columns()
    charts: list[dict] = []

    hist_column = target if target in numeric_cols else (numeric_cols[0] if numeric_cols else None)
    if hist_column:
        charts.append(
            {
                "type": "histogram",
                "columns": [hist_column],
                "purpose": "분포 확인",
                "figure": histogram_figure(df, hist_column),
            }
        )

    if numeric_cols:
        outliers = eda_engine.outlier_analysis(df, schema)
        box_column = max(outliers, key=lambda c: outliers[c]["outlier_ratio"], default=numeric_cols[0])
        charts.append(
            {
                "type": "box_plot",
                "columns": [box_column],
                "purpose": "이상치 탐지",
                "figure": boxplot_figure(df, box_column, outliers.get(box_column)),
            }
        )

    correlation = eda_engine.correlation_analysis(df, schema) if len(numeric_cols) >= 2 else None
    if correlation:
        charts.append(
            {
                "type": "correlation_heatmap",
                "columns": correlation["columns"],
                "purpose": "변수 관계 분석",
                "figure": correlation_heatmap_figure(correlation),
            }
        )

    missing = eda_engine.missing_value_analysis(df, schema)
    if missing["has_missing"]:
        charts.append(
            {
                "type": "missing_value_matrix",
                "columns": list(df.columns),
                "purpose": "데이터 품질 진단",
                "figure": missing_matrix_figure(missing),
            }
        )

    if categorical_cols:
        bar_column = min(
            categorical_cols,
            key=lambda c: schema.by_name(c).n_unique,
        )
        categories = eda_engine.category_analysis(df, schema)
        charts.append(
            {
                "type": "category_bar_chart",
                "columns": [bar_column],
                "purpose": "빈도 분석",
                "figure": category_bar_figure(df, bar_column, categories[bar_column]),
            }
        )

    if correlation:
        pair = _most_correlated_pair(correlation) or (numeric_cols[0], numeric_cols[1])
        charts.append(
            {
                "type": "scatter_plot",
                "columns": list(pair),
                "purpose": "변수 간 관계",
                "figure": scatter_figure(df, pair[0], pair[1]),
            }
        )

    if 2 <= len(numeric_cols) <= MAX_PAIRPLOT_COLUMNS:
        charts.append(
            {
                "type": "pair_plot",
                "columns": numeric_cols,
                "purpose": "다변량 탐색",
                "figure": pairplot_figure(df, numeric_cols),
            }
        )

    return charts[:6]


def build_detailed_visualizations(
    df: pd.DataFrame, schema: SchemaAnalysis, target: str | None = None
) -> dict:
    """Per-column figures for a deep-dive view (one histogram/box per numeric
    column, one bar chart per categorical column, plus overview charts)."""
    numeric_cols = schema.numeric_columns()
    categorical_cols = schema.categorical_columns()
    outliers = eda_engine.outlier_analysis(df, schema)
    categories = eda_engine.category_analysis(df, schema)

    return {
        "histograms": {c: histogram_figure(df, c) for c in numeric_cols},
        "box_plots": {c: boxplot_figure(df, c, outliers.get(c)) for c in numeric_cols},
        "category_bar_charts": {
            c: category_bar_figure(df, c, categories[c]) for c in categorical_cols
        },
    }
