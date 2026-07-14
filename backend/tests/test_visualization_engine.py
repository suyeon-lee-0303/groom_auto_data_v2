from app.services import visualization_engine as viz
from app.services.schema_analyzer import analyze_schema


def _chart_types(charts):
    return [c["type"] for c in charts]


def test_auto_visualizations_generic_df_within_4_to_6(generic_df):
    schema = analyze_schema(generic_df)
    charts = viz.build_auto_visualizations(generic_df, schema, target="income")
    assert 4 <= len(charts) <= 6
    for chart in charts:
        assert "figure" in chart
        assert "data" in chart["figure"]
        assert "layout" in chart["figure"]


def test_auto_visualizations_include_missing_matrix_when_missing_present(generic_df):
    schema = analyze_schema(generic_df)
    charts = viz.build_auto_visualizations(generic_df, schema)
    assert "missing_value_matrix" in _chart_types(charts)


def test_auto_visualizations_exclude_missing_matrix_when_no_missing(
    no_missing_no_categorical_df,
):
    schema = analyze_schema(no_missing_no_categorical_df)
    charts = viz.build_auto_visualizations(no_missing_no_categorical_df, schema)
    assert "missing_value_matrix" not in _chart_types(charts)
    # no categorical columns -> no category bar chart
    assert "category_bar_chart" not in _chart_types(charts)


def test_auto_visualizations_include_correlation_and_scatter_for_multi_numeric(
    no_missing_no_categorical_df,
):
    schema = analyze_schema(no_missing_no_categorical_df)
    charts = viz.build_auto_visualizations(no_missing_no_categorical_df, schema)
    types = _chart_types(charts)
    assert "correlation_heatmap" in types
    assert "scatter_plot" in types


def test_auto_visualizations_capped_at_six(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    charts = viz.build_auto_visualizations(mercedes_like_df, schema, target="y")
    assert len(charts) <= 6


def test_boxplot_figure_with_precomputed_stats(generic_df):
    schema = analyze_schema(generic_df)
    from app.services import eda_engine

    outliers = eda_engine.outlier_analysis(generic_df, schema)
    fig = viz.boxplot_figure(generic_df, "income", outliers["income"])
    assert fig["data"][0]["type"] == "box"


def test_pairplot_only_for_small_numeric_sets(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    charts = viz.build_auto_visualizations(mercedes_like_df, schema, target="y")
    # mercedes_like_df has 10 binary numeric columns + y -> more than
    # MAX_PAIRPLOT_COLUMNS, so pair_plot should not be generated
    assert "pair_plot" not in _chart_types(charts)
