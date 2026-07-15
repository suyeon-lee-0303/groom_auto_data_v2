"""Role-specific OpenAI agents for Phase 1 insights."""
from __future__ import annotations

import json
from typing import Any, Optional

from app.services.ai import openai_client
from app.services.ai.context_builder import build_dataset_context, chart_related_stats

LANG_RULE = "모든 응답은 한국어로 작성하세요. 실무자가 이해하기 쉬운 문장으로 쓰세요."


PROFILING_SYSTEM = f"""당신은 Data Profiling Agent입니다.
주어진 데이터셋 요약·스키마·EDA 통계를 바탕으로 Executive Summary를 작성합니다.
반드시 아래 섹션을 마크다운 형식으로 포함하세요:
## 데이터 개요
## 데이터 품질
## 주요 특징
## 추천 모델
## 예상 난이도
과장하지 말고 주어진 수치에 근거해 서술하세요.
{LANG_RULE}"""

FEATURE_SYSTEM = f"""당신은 EDA Interpretation Agent입니다.
Feature Importance 결과를 비즈니스/도메인 관점에서 해석합니다.
각 상위 피처가 target에 미치는 의미, 가능한 이유, 주의점을 짧게 설명하세요.
{LANG_RULE}"""

CHART_SYSTEM = f"""당신은 EDA Interpretation Agent입니다.
차트 타입과 관련 통계를 보고, 이 시각화가 보여주는 패턴·이상·다음 분석 액션을 2~5문장으로 해석합니다.
{LANG_RULE}"""

QA_SYSTEM = f"""당신은 Data Q&A Agent입니다.
제공된 데이터셋 컨텍스트(요약, 스키마, EDA)만을 근거로 사용자의 질문에 답합니다.
컨텍스트에 없는 내용은 추측하지 말고 모른다고 말하세요.
간결하고 정확한 한국어로 답하세요.
{LANG_RULE}"""


def _context_json(ctx: dict[str, Any]) -> str:
    return json.dumps(ctx, ensure_ascii=False, default=str)


def executive_summary(df, filename: str, target: Optional[str] = None) -> str:
    ctx = build_dataset_context(df, filename, target=target, include_feature_importance=bool(target))
    user = (
        "다음 데이터셋 컨텍스트를 읽고 Executive Summary를 작성하세요.\n\n"
        f"```json\n{_context_json(ctx)}\n```"
    )
    return openai_client.chat_completion(system=PROFILING_SYSTEM, user=user)


def interpret_features(df, filename: str, target: str) -> str:
    ctx = build_dataset_context(df, filename, target=target, include_feature_importance=True)
    fi = ctx.get("feature_importance")
    if not fi:
        raise ValueError("Feature Importance를 계산할 수 없습니다. target을 확인하세요.")
    user = (
        f"target={target} 기준 Feature Importance 해석을 작성하세요.\n\n"
        f"```json\n{_context_json({'filename': filename, 'summary': ctx['summary'], 'feature_importance': fi, 'correlation_top_pairs': ctx.get('correlation_top_pairs')})}\n```"
    )
    return openai_client.chat_completion(system=FEATURE_SYSTEM, user=user)


def interpret_chart(
    df,
    filename: str,
    *,
    chart_type: str,
    columns: list[str],
    title: Optional[str] = None,
    target: Optional[str] = None,
) -> str:
    ctx = build_dataset_context(df, filename, target=target, include_feature_importance=False)
    stats = chart_related_stats(ctx, chart_type, columns)
    payload = {
        "filename": filename,
        "title": title,
        "purpose_hint": chart_type,
        "stats": stats,
        "summary": ctx.get("summary"),
    }
    user = (
        "다음 차트 메타데이터와 관련 통계를 해석하세요.\n\n"
        f"```json\n{_context_json(payload)}\n```"
    )
    return openai_client.chat_completion(system=CHART_SYSTEM, user=user)


def answer_question(
    df,
    filename: str,
    question: str,
    *,
    target: Optional[str] = None,
    history: list[dict[str, str]] | None = None,
) -> str:
    ctx = build_dataset_context(df, filename, target=target, include_feature_importance=bool(target))
    user = (
        f"질문: {question}\n\n"
        f"데이터셋 컨텍스트:\n```json\n{_context_json(ctx)}\n```"
    )
    # Keep only recent turns to limit tokens
    trimmed = (history or [])[-6:]
    return openai_client.chat_completion(system=QA_SYSTEM, user=user, history=trimmed)
