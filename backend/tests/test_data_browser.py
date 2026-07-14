from app.services.data_browser import get_dataset_rows


def test_get_dataset_rows_pagination(generic_df):
    result = get_dataset_rows(generic_df, page=1, page_size=10)
    assert len(result["rows"]) == 10
    assert result["n_rows_total"] == len(generic_df)
    assert result["n_rows_filtered"] == len(generic_df)
    assert result["page"] == 1
    assert result["n_pages"] == -(-len(generic_df) // 10)


def test_get_dataset_rows_search_filters(generic_df):
    result = get_dataset_rows(generic_df, page=1, page_size=1000, search="Seoul")
    assert result["n_rows_filtered"] < result["n_rows_total"]
    assert all(row["city"] == "Seoul" for row in result["rows"])


def test_get_dataset_rows_search_no_match(generic_df):
    result = get_dataset_rows(generic_df, page=1, page_size=10, search="no_such_value_xyz")
    assert result["n_rows_filtered"] == 0
    assert result["rows"] == []


def test_get_dataset_rows_page_out_of_range_clamped(generic_df):
    result = get_dataset_rows(generic_df, page=9999, page_size=10)
    assert result["page"] == result["n_pages"]
    assert len(result["rows"]) > 0


def test_get_dataset_rows_are_json_safe_with_missing_values(generic_df):
    result = get_dataset_rows(generic_df, page=1, page_size=len(generic_df))
    # rows with missing "income" should serialize to None, not NaN
    incomes = [row["income"] for row in result["rows"]]
    assert None in incomes
    assert all(v is None or isinstance(v, float) for v in incomes)
