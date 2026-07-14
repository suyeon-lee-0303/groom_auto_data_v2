import pytest

from app.core.errors import SampleDatasetNotFoundError
from app.services import sample_datasets


def test_list_sample_datasets_includes_benz_and_naval():
    ids = {item.id for item in sample_datasets.list_sample_datasets()}
    assert "benz-greener-manufacturing" in ids
    assert "naval-gas-turbine" in ids


def test_get_sample_dataset_info_unknown_id_raises():
    with pytest.raises(SampleDatasetNotFoundError):
        sample_datasets.get_sample_dataset_info("does-not-exist")


def test_load_benz_sample_dataframe():
    info, df = sample_datasets.load_sample_dataframe("benz-greener-manufacturing")
    assert info.default_target == "y"
    assert "y" in df.columns
    assert "X0" in df.columns
    assert len(df) > 0


def test_load_naval_sample_dataframe_generates_column_names():
    info, df = sample_datasets.load_sample_dataframe("naval-gas-turbine")
    assert info.default_target is None
    assert list(df.columns)[:3] == ["col_0", "col_1", "col_2"]
    assert len(df) > 0
    assert df.shape[1] == 18
