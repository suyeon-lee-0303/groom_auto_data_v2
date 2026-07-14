"""Registry of bundled example datasets the user can pick without uploading
a file themselves. Loading a sample reuses the same data_loader parsing path
as a regular upload, so header/encoding/delimiter detection still applies.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd

from app.core.config import DATA_DIR
from app.core.errors import SampleDatasetNotFoundError
from app.services import data_loader


@dataclass(frozen=True)
class SampleDatasetInfo:
    id: str
    name: str
    description: str
    filename: str
    default_target: Optional[str]


SAMPLE_DATASETS: list[SampleDatasetInfo] = [
    SampleDatasetInfo(
        id="benz-greener-manufacturing",
        name="Mercedes-Benz Greener Manufacturing (sample)",
        description=(
            "자동차 생산 라인의 테스트 통과 시간을 예측하는 제조 데이터셋 샘플 "
            "(100행, 익명화된 범주형 변수 X0~X8과 다수의 이진 변수, 연속형 타깃 y 포함)"
        ),
        filename="benz-train-100.csv",
        default_target="y",
    ),
    SampleDatasetInfo(
        id="naval-gas-turbine",
        name="Naval Propulsion Plant Gas Turbine Sensor Data",
        description=(
            "함정 가스터빈 추진 시스템의 센서 측정치 데이터셋 샘플 "
            "(헤더 없음, 전부 수치형 센서 변수로 구성)"
        ),
        filename="naval_gas_turbine_data.csv",
        default_target=None,
    ),
]


def list_sample_datasets() -> list[SampleDatasetInfo]:
    return SAMPLE_DATASETS


def get_sample_dataset_info(sample_id: str) -> SampleDatasetInfo:
    for item in SAMPLE_DATASETS:
        if item.id == sample_id:
            return item
    raise SampleDatasetNotFoundError(f"샘플 데이터셋을 찾을 수 없습니다: {sample_id}")


def load_sample_dataframe(sample_id: str) -> tuple[SampleDatasetInfo, pd.DataFrame]:
    info = get_sample_dataset_info(sample_id)
    path = DATA_DIR / info.filename
    raw = path.read_bytes()
    df = data_loader.load_dataframe(info.filename, raw)
    return info, df
