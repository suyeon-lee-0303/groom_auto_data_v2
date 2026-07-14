"""Sample dataset endpoints: list bundled example datasets and load one of
them straight into the dataset store, running the same basic analysis
(summary + curated auto visualizations) an uploaded file would get."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.core.errors import ParseError, SampleDatasetNotFoundError, UnsupportedFileError
from app.core.storage import dataset_store
from app.models.schemas import column_infos
from app.services import sample_datasets, schema_analyzer, visualization_engine

router = APIRouter(prefix="/api/v1/sample-datasets", tags=["sample-datasets"])


@router.get("")
async def list_sample_datasets() -> list[dict]:
    return [
        {
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "default_target": item.default_target,
        }
        for item in sample_datasets.list_sample_datasets()
    ]


@router.post("/{sample_id}/load")
async def load_sample_dataset(sample_id: str, target: Optional[str] = Query(default=None)) -> dict:
    try:
        info, df = sample_datasets.load_sample_dataframe(sample_id)
    except SampleDatasetNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (UnsupportedFileError, ParseError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    effective_target = target if target is not None else info.default_target
    if effective_target is not None and effective_target not in df.columns:
        raise HTTPException(
            status_code=400, detail=f"target 컬럼을 찾을 수 없습니다: {effective_target}"
        )

    schema = schema_analyzer.analyze_schema(df)
    record = dataset_store.add(info.filename, df)
    summary = schema_analyzer.build_dataset_summary(df, schema)
    charts = visualization_engine.build_auto_visualizations(df, schema, target=effective_target)

    return {
        "dataset_id": record.dataset_id,
        "sample_id": info.id,
        "name": info.name,
        "filename": info.filename,
        "target": effective_target,
        "columns": column_infos(schema),
        "summary": summary,
        "visualizations": {"charts": charts},
    }
