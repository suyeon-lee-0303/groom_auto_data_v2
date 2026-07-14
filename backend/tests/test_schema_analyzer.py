from app.services.schema_analyzer import analyze_schema, build_dataset_summary


def test_analyze_schema_classifies_generic_columns(generic_df):
    schema = analyze_schema(generic_df)

    age = schema.by_name("age")
    assert age.semantic_type == "numeric"

    city = schema.by_name("city")
    assert city.semantic_type == "categorical"

    is_active = schema.by_name("is_active")
    assert is_active.semantic_type == "numeric"
    assert is_active.is_binary is True

    income = schema.by_name("income")
    assert income.n_missing == 20


def test_id_like_detection(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    id_col = schema.by_name("ID")
    assert id_col.is_id_like is True
    assert "ID" in schema.id_like_columns()
    # id-like columns are excluded from numeric_columns by default
    assert "ID" not in schema.numeric_columns()
    assert "ID" in schema.numeric_columns(exclude_id_like=False)


def test_categorical_columns_detected(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    categorical = set(schema.categorical_columns())
    assert {"X0", "X1", "X2", "X3", "X4", "X5", "X6", "X8"}.issubset(categorical)


def test_binary_columns_detected(mercedes_like_df):
    schema = analyze_schema(mercedes_like_df)
    binary_cols = set(schema.binary_columns())
    assert {"X10", "X11", "X12"}.issubset(binary_cols)


def test_no_missing_dataset_has_zero_missing_ratio(no_missing_no_categorical_df):
    schema = analyze_schema(no_missing_no_categorical_df)
    for col in schema.columns:
        assert col.n_missing == 0
        assert col.missing_ratio == 0.0


def test_build_dataset_summary(generic_df):
    schema = analyze_schema(generic_df)
    summary = build_dataset_summary(generic_df, schema)

    assert summary["n_rows"] == len(generic_df)
    assert summary["n_columns"] == len(generic_df.columns)
    assert summary["n_missing_total"] == 20
    assert summary["n_duplicate_rows"] >= 1
    assert summary["n_numeric_columns"] > 0
    assert summary["n_categorical_columns"] > 0


def test_high_cardinality_detection():
    import numpy as np
    import pandas as pd

    n = 100
    df = pd.DataFrame(
        {
            "free_text": [f"unique_value_{i}" for i in range(n)],
            "low_card": np.random.default_rng(0).choice(["a", "b", "c"], size=n),
        }
    )
    schema = analyze_schema(df)
    assert schema.by_name("free_text").is_high_cardinality is True
    assert schema.by_name("low_card").is_high_cardinality is False
