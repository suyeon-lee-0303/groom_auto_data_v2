"""Tests for OpenAI AI insight routes (OpenAI calls are mocked)."""
import io
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.core.errors import OpenAINotConfiguredError, OpenAIRequestError
from app.core.storage import dataset_store
from app.main import app
from app.services.ai import context_builder

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_dataset_store():
    dataset_store._datasets.clear()
    yield
    dataset_store._datasets.clear()


def _upload_sample() -> str:
    csv_content = (
        "id,age,income,city,y\n"
        "1,25,50000,Seoul,10.5\n"
        "2,30,60000,Busan,12.1\n"
        "3,40,,Seoul,9.8\n"
        "4,35,55000,Incheon,11.0\n"
        "5,28,52000,Busan,10.2\n"
    )
    resp = client.post(
        "/api/v1/datasets",
        files={"file": ("sample.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")},
    )
    assert resp.status_code == 200
    return resp.json()["dataset_id"]


def test_context_builder_omits_full_dataframe(generic_df):
    ctx = context_builder.build_dataset_context(generic_df, "t.csv", target="income")
    assert "summary" in ctx
    assert "columns" in ctx
    assert "missing_top" in ctx
    assert ctx["feature_importance"] is not None
    assert "matrix" not in str(ctx.get("missing_top"))


def test_ai_summary_returns_markdown():
    dataset_id = _upload_sample()
    with patch("app.services.ai.agents.openai_client.chat_completion", return_value="## 데이터 개요\n테스트 요약"):
        resp = client.post(f"/api/v1/datasets/{dataset_id}/ai/summary")
    assert resp.status_code == 200
    body = resp.json()
    assert body["dataset_id"] == dataset_id
    assert "데이터 개요" in body["markdown"]


def test_ai_features_requires_target():
    dataset_id = _upload_sample()
    resp = client.post(f"/api/v1/datasets/{dataset_id}/ai/features")
    assert resp.status_code == 400


def test_ai_features_with_target():
    dataset_id = _upload_sample()
    with patch(
        "app.services.ai.agents.openai_client.chat_completion",
        return_value="age가 중요한 변수입니다.",
    ):
        resp = client.post(f"/api/v1/datasets/{dataset_id}/ai/features?target=y")
    assert resp.status_code == 200
    assert "중요한" in resp.json()["markdown"]


def test_ai_charts():
    dataset_id = _upload_sample()
    with patch(
        "app.services.ai.agents.openai_client.chat_completion",
        return_value="오른쪽으로 긴 꼬리 분포입니다.",
    ):
        resp = client.post(
            f"/api/v1/datasets/{dataset_id}/ai/charts",
            json={"chart_type": "histogram", "columns": ["y"], "title": "y 분포"},
        )
    assert resp.status_code == 200
    assert "꼬리" in resp.json()["markdown"]


def test_ai_ask():
    dataset_id = _upload_sample()
    with patch(
        "app.services.ai.agents.openai_client.chat_completion",
        return_value="행 개수는 5개입니다.",
    ):
        resp = client.post(
            f"/api/v1/datasets/{dataset_id}/ai/ask",
            json={"question": "행이 몇 개인가요?", "history": []},
        )
    assert resp.status_code == 200
    assert "5" in resp.json()["markdown"]


def test_ai_ask_empty_question():
    dataset_id = _upload_sample()
    resp = client.post(
        f"/api/v1/datasets/{dataset_id}/ai/ask",
        json={"question": "   "},
    )
    assert resp.status_code == 400


def test_ai_unknown_dataset_404():
    resp = client.post("/api/v1/datasets/does-not-exist/ai/summary")
    assert resp.status_code == 404


def test_ai_not_configured_503():
    dataset_id = _upload_sample()
    with patch(
        "app.services.ai.agents.openai_client.chat_completion",
        side_effect=OpenAINotConfiguredError("OPENAI_API_KEY가 설정되지 않았습니다."),
    ):
        resp = client.post(f"/api/v1/datasets/{dataset_id}/ai/summary")
    assert resp.status_code == 503


def test_ai_request_error_502():
    dataset_id = _upload_sample()
    with patch(
        "app.services.ai.agents.openai_client.chat_completion",
        side_effect=OpenAIRequestError("timeout"),
    ):
        resp = client.post(f"/api/v1/datasets/{dataset_id}/ai/summary")
    assert resp.status_code == 502
