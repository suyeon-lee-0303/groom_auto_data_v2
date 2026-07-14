import io

import pandas as pd
import pytest

from app.core.errors import ParseError, UnsupportedFileError
from app.services import data_loader


def test_load_dataframe_csv_comma():
    raw = b"a,b,c\n1,2,3\n4,5,6\n"
    df = data_loader.load_dataframe("data.csv", raw)
    assert list(df.columns) == ["a", "b", "c"]
    assert len(df) == 2


def test_load_dataframe_csv_semicolon_delimiter_autodetected():
    raw = b"a;b;c\n1;2;3\n4;5;6\n"
    df = data_loader.load_dataframe("data.csv", raw)
    assert list(df.columns) == ["a", "b", "c"]
    assert df.iloc[0]["b"] == 2


def test_load_dataframe_tsv():
    raw = b"a\tb\tc\n1\t2\t3\n"
    df = data_loader.load_dataframe("data.tsv", raw)
    assert list(df.columns) == ["a", "b", "c"]


def test_load_dataframe_xlsx(tmp_path):
    path = tmp_path / "data.xlsx"
    pd.DataFrame({"x": [1, 2], "y": [3, 4]}).to_excel(path, index=False)
    raw = path.read_bytes()
    df = data_loader.load_dataframe("data.xlsx", raw)
    assert list(df.columns) == ["x", "y"]
    assert len(df) == 2


def test_unsupported_extension_raises():
    with pytest.raises(UnsupportedFileError):
        data_loader.load_dataframe("data.json", b"{}")


def test_no_extension_raises():
    with pytest.raises(UnsupportedFileError):
        data_loader.load_dataframe("data", b"a,b\n1,2\n")


def test_malformed_xlsx_raises_parse_error():
    with pytest.raises(ParseError):
        data_loader.load_dataframe("data.xlsx", b"not a real xlsx file")


def test_detect_encoding_defaults_for_empty_bytes():
    assert data_loader.detect_encoding(b"") == "utf-8"


def test_detect_delimiter_falls_back_to_comma_for_single_column():
    assert data_loader.detect_delimiter("single_column\nvalue1\nvalue2\n") == ","


def test_load_dataframe_with_header_keeps_header_names():
    raw = b"name,age\nAlice,30\nBob,25\n"
    df = data_loader.load_dataframe("data.csv", raw)
    assert list(df.columns) == ["name", "age"]
    assert len(df) == 2


def test_load_dataframe_without_header_generates_column_names():
    raw = b"1.5,2.5,3.5\n4.5,5.5,6.5\n7.5,8.5,9.5\n"
    df = data_loader.load_dataframe("data.csv", raw)
    assert list(df.columns) == ["col_0", "col_1", "col_2"]
    assert len(df) == 3


def test_detect_has_header_true_for_labeled_csv():
    text = "name,age\nAlice,30\nBob,25\nCarol,40\n"
    assert data_loader.detect_has_header(text) is True


def test_detect_has_header_false_for_all_numeric_csv():
    text = "1.5,2.5\n4.5,5.5\n7.5,8.5\n9.1,2.2\n"
    assert data_loader.detect_has_header(text) is False
