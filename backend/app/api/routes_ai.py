"""OpenAI Phase 1 insight routes under /api/v1/datasets/{id}/ai/*."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.core.config import settings
from app.core.errors import DatasetNotFoundError, OpenAINotConfiguredError, OpenAIRequestError
from app.core.storage import dataset_store
from app.models.schemas import AiAskRequest, AiChartRequest, AiInsightResponse
from app.services.ai import agents

router = APIRouter(prefix="/api/v1/datasets", tags=["ai"])


def _get_dataset(dataset_id: str):
    try:
        return dataset_store.get(dataset_id)
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def _validate_target(df, target: Optional[str]) -> None:
    if target is not None and target not in df.columns:
        raise HTTPException(status_code=400, detail=f"target 컬럼을 찾을 수 없습니다: {target}")


def _run_agent(fn, *args, **kwargs) -> str:
    try:
        return fn(*args, **kwargs)
    except OpenAINotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except OpenAIRequestError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _response(dataset_id: str, markdown: str) -> AiInsightResponse:
    return AiInsightResponse(dataset_id=dataset_id, markdown=markdown, model=settings.openai_model)


@router.post("/{dataset_id}/ai/summary", response_model=AiInsightResponse)
async def ai_executive_summary(
    dataset_id: str, target: Optional[str] = Query(default=None)
) -> AiInsightResponse:
    record = _get_dataset(dataset_id)
    _validate_target(record.df, target)
    text = _run_agent(agents.executive_summary, record.df, record.filename, target)
    return _response(record.dataset_id, text)


@router.post("/{dataset_id}/ai/features", response_model=AiInsightResponse)
async def ai_feature_interpretation(
    dataset_id: str, target: Optional[str] = Query(default=None)
) -> AiInsightResponse:
    if not target:
        raise HTTPException(status_code=400, detail="Feature 해석에는 target 쿼리가 필요합니다.")
    record = _get_dataset(dataset_id)
    _validate_target(record.df, target)
    text = _run_agent(agents.interpret_features, record.df, record.filename, target)
    return _response(record.dataset_id, text)


@router.post("/{dataset_id}/ai/charts", response_model=AiInsightResponse)
async def ai_chart_interpretation(dataset_id: str, body: AiChartRequest) -> AiInsightResponse:
    record = _get_dataset(dataset_id)
    _validate_target(record.df, body.target)
    text = _run_agent(
        agents.interpret_chart,
        record.df,
        record.filename,
        chart_type=body.chart_type,
        columns=body.columns,
        title=body.title,
        target=body.target,
    )
    return _response(record.dataset_id, text)


@router.post("/{dataset_id}/ai/ask", response_model=AiInsightResponse)
async def ai_ask(dataset_id: str, body: AiAskRequest) -> AiInsightResponse:
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="question이 비어 있습니다.")
    record = _get_dataset(dataset_id)
    _validate_target(record.df, body.target)
    history = [{"role": t.role, "content": t.content} for t in body.history]
    text = _run_agent(
        agents.answer_question,
        record.df,
        record.filename,
        body.question.strip(),
        target=body.target,
        history=history,
    )
    return _response(record.dataset_id, text)
