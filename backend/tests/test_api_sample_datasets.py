import pytest
from fastapi.testclient import TestClient

from app.core.storage import dataset_store
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_dataset_store():
    dataset_store._datasets.clear()
    yield
    dataset_store._datasets.clear()


def test_list_sample_datasets_endpoint():
    resp = client.get("/api/v1/sample-datasets")
    assert resp.status_code == 200
    body = resp.json()
    ids = {item["id"] for item in body}
    assert "benz-greener-manufacturing" in ids
    assert "naval-gas-turbine" in ids


def test_load_benz_sample_dataset_runs_basic_analysis_with_default_target():
    resp = client.post("/api/v1/sample-datasets/benz-greener-manufacturing/load")
    assert resp.status_code == 200
    body = resp.json()
    assert body["target"] == "y"
    assert body["summary"]["n_rows"] > 0
    assert 4 <= len(body["visualizations"]["charts"]) <= 6

    # the returned dataset_id should be usable against the regular dataset endpoints
    dataset_id = body["dataset_id"]
    eda_resp = client.get(f"/api/v1/datasets/{dataset_id}/eda", params={"target": "y"})
    assert eda_resp.status_code == 200
    assert eda_resp.json()["feature_importance"] is not None


def test_load_naval_sample_dataset_without_target():
    resp = client.post("/api/v1/sample-datasets/naval-gas-turbine/load")
    assert resp.status_code == 200
    body = resp.json()
    assert body["target"] is None
    assert body["summary"]["n_numeric_columns"] == 18
    assert len(body["visualizations"]["charts"]) >= 1


def test_load_unknown_sample_dataset_returns_404():
    resp = client.post("/api/v1/sample-datasets/does-not-exist/load")
    assert resp.status_code == 404


def test_load_sample_dataset_with_invalid_target_override_returns_400():
    resp = client.post(
        "/api/v1/sample-datasets/benz-greener-manufacturing/load",
        params={"target": "nonexistent_column"},
    )
    assert resp.status_code == 400
