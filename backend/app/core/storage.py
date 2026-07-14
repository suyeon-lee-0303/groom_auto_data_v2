"""In-memory dataset store keyed by uuid. Not persisted across restarts."""
from __future__ import annotations

import uuid
from dataclasses import dataclass

import pandas as pd

from app.core.errors import DatasetNotFoundError


@dataclass
class StoredDataset:
    dataset_id: str
    filename: str
    df: pd.DataFrame


class DatasetStore:
    def __init__(self) -> None:
        self._datasets: dict[str, StoredDataset] = {}

    def add(self, filename: str, df: pd.DataFrame) -> StoredDataset:
        dataset_id = str(uuid.uuid4())
        record = StoredDataset(dataset_id=dataset_id, filename=filename, df=df)
        self._datasets[dataset_id] = record
        return record

    def get(self, dataset_id: str) -> StoredDataset:
        try:
            return self._datasets[dataset_id]
        except KeyError as exc:
            raise DatasetNotFoundError(f"dataset을 찾을 수 없습니다: {dataset_id}") from exc


dataset_store = DatasetStore()
