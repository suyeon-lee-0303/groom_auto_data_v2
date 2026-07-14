"""Data Upload: encoding/delimiter detection and CSV/TSV/XLSX parsing."""
from __future__ import annotations

import csv
import io

import pandas as pd
from charset_normalizer import from_bytes

from app.core.errors import ParseError, UnsupportedFileError

SUPPORTED_EXTENSIONS = {"csv", "tsv", "xlsx"}
_SNIFFER_SAMPLE_SIZE = 65536


def _extension_of(filename: str) -> str:
    if "." not in filename:
        raise UnsupportedFileError(f"파일 확장자를 확인할 수 없습니다: {filename}")
    return filename.rsplit(".", 1)[-1].lower()


def detect_encoding(raw: bytes) -> str:
    """Detect text encoding of a byte buffer, defaulting to utf-8."""
    if not raw:
        return "utf-8"
    match = from_bytes(raw).best()
    return match.encoding if match else "utf-8"


def detect_delimiter(text: str) -> str:
    """Detect the field delimiter of CSV/TSV-like text, defaulting to comma."""
    sample = text[:_SNIFFER_SAMPLE_SIZE]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        return ","


def detect_has_header(text: str, delimiter: str = ",") -> bool:
    """Detect whether the first row is a header row rather than data.

    Defaults to True (pandas' own default) when detection is inconclusive,
    since headerless delimited files are the exception rather than the rule.
    """
    sample = text[:_SNIFFER_SAMPLE_SIZE]
    try:
        return csv.Sniffer().has_header(sample)
    except csv.Error:
        return True


def load_dataframe(filename: str, raw: bytes) -> pd.DataFrame:
    """Parse an uploaded file's raw bytes into a DataFrame.

    Supports CSV, TSV and XLSX. Encoding, delimiter and header presence are
    auto-detected for delimited text formats; a dataset with no header row
    gets generic `col_0, col_1, ...` column names.
    """
    ext = _extension_of(filename)
    if ext not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileError(
            f"지원하지 않는 파일 형식입니다: .{ext} (지원: {', '.join(sorted(SUPPORTED_EXTENSIONS))})"
        )

    try:
        if ext == "xlsx":
            return pd.read_excel(io.BytesIO(raw), engine="openpyxl")

        encoding = detect_encoding(raw)
        text = raw.decode(encoding, errors="replace")
        delimiter = "\t" if ext == "tsv" else detect_delimiter(text)
        has_header = detect_has_header(text, delimiter)
        header_row = 0 if has_header else None
        df = pd.read_csv(io.StringIO(text), sep=delimiter, engine="python", header=header_row)
        if not has_header:
            df.columns = [f"col_{i}" for i in range(len(df.columns))]
        return df
    except UnsupportedFileError:
        raise
    except Exception as exc:  # noqa: BLE001 - surface as domain error
        raise ParseError(f"파일을 파싱하는 중 오류가 발생했습니다: {exc}") from exc
