import io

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


def _upload_csv(content: str, filename: str = "data.csv"):
    return client.post(
        "/api/v1/datasets",
        files={"file": (filename, io.BytesIO(content.encode("utf-8")), "text/csv")},
    )


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_upload_csv_returns_dataset_metadata():
    csv_content = "id,age,city,y\n1,25,Seoul,10.5\n2,30,Busan,12.1\n3,,Seoul,9.8\n"
    resp = _upload_csv(csv_content)
    assert resp.status_code == 200
    body = resp.json()
    assert body["n_rows"] == 3
    assert body["n_columns"] == 4
    assert "dataset_id" in body
    column_names = {c["name"] for c in body["columns"]}
    assert column_names == {"id", "age", "city", "y"}


def test_upload_unsupported_file_returns_400():
    resp = client.post(
        "/api/v1/datasets",
        files={"file": ("data.json", io.BytesIO(b"{}"), "application/json")},
    )
    assert resp.status_code == 400


def test_summary_endpoint():
    csv_content = "id,age,city,y\n1,25,Seoul,10.5\n2,30,Busan,12.1\n3,,Seoul,9.8\n"
    dataset_id = _upload_csv(csv_content).json()["dataset_id"]

    resp = client.get(f"/api/v1/datasets/{dataset_id}/summary")
    assert resp.status_code == 200
    body = resp.json()
    assert body["n_rows"] == 3
    assert body["n_missing_total"] == 1


def test_eda_endpoint_without_target():
    csv_content = "id,age,city,y\n1,25,Seoul,10.5\n2,30,Busan,12.1\n3,40,Seoul,9.8\n"
    dataset_id = _upload_csv(csv_content).json()["dataset_id"]

    resp = client.get(f"/api/v1/datasets/{dataset_id}/eda")
    assert resp.status_code == 200
    body = resp.json()
    assert body["feature_importance"] is None
    assert "missing_values" in body
    assert "outliers" in body


def test_eda_endpoint_with_target():
    csv_content = (
        "id,age,city,y\n"
        + "".join(f"{i},{20+i},{'Seoul' if i % 2 else 'Busan'},{10 + i * 0.1}\n" for i in range(30))
    )
    dataset_id = _upload_csv(csv_content).json()["dataset_id"]

    resp = client.get(f"/api/v1/datasets/{dataset_id}/eda", params={"target": "y"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["feature_importance"] is not None
    assert body["feature_importance"]["task_type"] == "regression"


def test_eda_endpoint_invalid_target_returns_400():
    csv_content = "a,b\n1,2\n3,4\n"
    dataset_id = _upload_csv(csv_content).json()["dataset_id"]

    resp = client.get(f"/api/v1/datasets/{dataset_id}/eda", params={"target": "nonexistent"})
    assert resp.status_code == 400


def test_visualizations_endpoint():
    csv_content = (
        "a,b,cat\n"
        + "".join(f"{i},{i*2},{'x' if i % 2 else 'y'}\n" for i in range(20))
    )
    dataset_id = _upload_csv(csv_content).json()["dataset_id"]

    resp = client.get(f"/api/v1/datasets/{dataset_id}/visualizations")
    assert resp.status_code == 200
    body = resp.json()
    assert 1 <= len(body["charts"]) <= 6
    for chart in body["charts"]:
        assert "figure" in chart
        assert "type" in chart


def test_dataset_not_found_returns_404():
    resp = client.get("/api/v1/datasets/does-not-exist/summary")
    assert resp.status_code == 404

    resp = client.get("/api/v1/datasets/does-not-exist/eda")
    assert resp.status_code == 404

    resp = client.get("/api/v1/datasets/does-not-exist/visualizations")
    assert resp.status_code == 404

    resp = client.get("/api/v1/datasets/does-not-exist/rows")
    assert resp.status_code == 404


def test_rows_endpoint_pagination_and_search():
    csv_content = "a,b,cat\n" + "".join(
        f"{i},{i*2},{'x' if i % 2 else 'y'}\n" for i in range(25)
    )
    dataset_id = _upload_csv(csv_content).json()["dataset_id"]

    resp = client.get(f"/api/v1/datasets/{dataset_id}/rows", params={"page": 1, "page_size": 10})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["rows"]) == 10
    assert body["n_rows_total"] == 25
    assert body["n_rows_filtered"] == 25
    assert body["n_pages"] == 3
    assert {c["name"] for c in body["columns"]} == {"a", "b", "cat"}

    resp = client.get(f"/api/v1/datasets/{dataset_id}/rows", params={"search": "y"})
    assert resp.status_code == 200
    filtered_body = resp.json()
    assert filtered_body["n_rows_filtered"] < filtered_body["n_rows_total"]
