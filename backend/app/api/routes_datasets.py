from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, UploadFile

from app.core.errors import DatasetNotFoundError, ParseError, UnsupportedFileError
from app.core.storage import dataset_store
from app.models.schemas import DatasetSummaryResponse, UploadResponse, column_infos
from app.services import (
    data_browser,
    data_loader,
    eda_engine,
    schema_analyzer,
    visualization_engine,
)

router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"])


@router.post("", response_model=UploadResponse)
async def upload_dataset(file: UploadFile) -> UploadResponse:
    raw = await file.read()
    try:
        df = data_loader.load_dataframe(file.filename, raw)
    except UnsupportedFileError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    schema = schema_analyzer.analyze_schema(df)
    record = dataset_store.add(file.filename, df)
    return UploadResponse(
        dataset_id=record.dataset_id,
        filename=record.filename,
        n_rows=len(df),
        n_columns=len(df.columns),
        columns=column_infos(schema),
    )


def _get_dataset(dataset_id: str):
    try:
        return dataset_store.get(dataset_id)
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def _validate_target(df, target: Optional[str]) -> None:
    if target is not None and target not in df.columns:
        raise HTTPException(status_code=400, detail=f"target 컬럼을 찾을 수 없습니다: {target}")


@router.get("/{dataset_id}/summary", response_model=DatasetSummaryResponse)
async def get_dataset_summary(dataset_id: str) -> DatasetSummaryResponse:
    record = _get_dataset(dataset_id)
    schema = schema_analyzer.analyze_schema(record.df)
    summary = schema_analyzer.build_dataset_summary(record.df, schema)
    return DatasetSummaryResponse(dataset_id=record.dataset_id, filename=record.filename, **summary)


@router.get("/{dataset_id}/eda")
async def get_dataset_eda(dataset_id: str, target: Optional[str] = Query(default=None)) -> dict:
    record = _get_dataset(dataset_id)
    _validate_target(record.df, target)
    schema = schema_analyzer.analyze_schema(record.df)
    return eda_engine.run_eda(record.df, schema, target=target)


@router.get("/{dataset_id}/visualizations")
async def get_dataset_visualizations(
    dataset_id: str, target: Optional[str] = Query(default=None)
) -> dict:
    record = _get_dataset(dataset_id)
    _validate_target(record.df, target)
    schema = schema_analyzer.analyze_schema(record.df)
    charts = visualization_engine.build_auto_visualizations(record.df, schema, target=target)
    return {"dataset_id": record.dataset_id, "charts": charts}


@router.get("/{dataset_id}/rows")
async def get_dataset_rows(
    dataset_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=data_browser.DEFAULT_PAGE_SIZE, ge=1, le=data_browser.MAX_PAGE_SIZE),
    search: Optional[str] = Query(default=None),
) -> dict:
    record = _get_dataset(dataset_id)
    schema = schema_analyzer.analyze_schema(record.df)
    result = data_browser.get_dataset_rows(record.df, page=page, page_size=page_size, search=search)
    return {
        "dataset_id": record.dataset_id,
        "columns": column_infos(schema),
        **result,
    }
