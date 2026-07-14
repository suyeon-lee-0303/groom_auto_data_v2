from app.services import eda_engine
from app.services.schema_analyzer import analyze_schema


def test_missing_value_analysis(generic_df):
    schema = analyze_schema(generic_df)
    result = eda_engine.missing_value_analysis(generic_df, schema)

    assert result["has_missing"] is True
    assert result["per_column"]["income"]["n_missing"] == 20
    assert result["per_column"]["age"]["n_missing"] == 0
    assert result["matrix"]["n_rows_total"] == len(generic_df)


def test_missing_value_analysis_no_missing(no_missing_no_categorical_df):
    schema = analyze_schema(no_missing_no_categorical_df)
    result = eda_engine.missing_value_analysis(no_missing_no_categorical_df, schema)
    assert result["has_missing"] is False


def test_outlier_analysis_detects_injected_outliers(generic_df):
    schema = analyze_schema(generic_df)
    result = eda_engine.outlier_analysis(generic_df, schema)

    assert "income" in result
    assert result["income"]["n_outliers"] >= 2
    assert result["income"]["lower_bound"] < result["income"]["q1"]
    assert result["income"]["upper_bound"] > result["income"]["q3"]


def test_distribution_analysis(generic_df):
    schema = analyze_schema(generic_df)
    result = eda_engine.distribution_analysis(generic_df, schema)

    assert "age" in result
    stats = result["age"]
    assert stats["min"] <= stats["mean"] <= stats["max"]
    assert sum(stats["histogram"]["counts"]) <= len(generic_df)
    assert len(stats["histogram"]["bin_edges"]) == len(stats["histogram"]["counts"]) + 1


def test_correlation_analysis_returns_none_when_insufficient_numeric_columns():
    import pandas as pd

    df = pd.DataFrame({"only_numeric": [1, 2, 3], "cat": ["a", "b", "c"]})
    schema = analyze_schema(df)
    assert eda_engine.correlation_analysis(df, schema) is None


def test_correlation_analysis_shape(generic_df):
    schema = analyze_schema(generic_df)
    correlation = eda_engine.correlation_analysis(generic_df, schema)
    assert correlation is not None
    n = len(correlation["columns"])
    assert len(correlation["pearson"]) == n
    assert len(correlation["pearson"][0]) == n
    assert len(correlation["spearman"]) == n


def test_category_analysis_top_n_and_other_bucket(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    result = eda_engine.category_analysis(mercedes_like_df, schema, top_n=2)
    for col_result in result.values():
        assert len(col_result["categories"]) <= 3  # top_n + possible "기타"


def test_feature_importance_regression(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    result = eda_engine.feature_importance_analysis(mercedes_like_df, schema, target="y")

    assert result["task_type"] == "regression"
    assert result["target"] == "y"
    assert len(result["features"]) > 0
    # ID column must be excluded from features (id-like)
    feature_names = {f["name"] for f in result["features"]}
    assert "ID" not in feature_names
    assert "y" not in feature_names
    # importances should sum close to 1 for a RandomForest
    total_importance = sum(f["importance"] for f in result["features"])
    assert 0.9 <= total_importance <= 1.1


def test_feature_importance_classification(generic_df):
    schema = analyze_schema(generic_df)
    result = eda_engine.feature_importance_analysis(generic_df, schema, target="is_active")
    assert result["task_type"] == "classification"


def test_run_eda_without_target_skips_feature_importance(generic_df):
    schema = analyze_schema(generic_df)
    result = eda_engine.run_eda(generic_df, schema)
    assert result["feature_importance"] is None


def test_run_eda_with_target_includes_feature_importance(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    result = eda_engine.run_eda(mercedes_like_df, schema, target="y")
    assert result["feature_importance"] is not None
    assert result["feature_importance"]["task_type"] == "regression"
