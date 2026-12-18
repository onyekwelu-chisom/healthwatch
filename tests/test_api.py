import json

import pytest
from fastapi.testclient import TestClient

from healthwatch import api
from healthwatch.checker import CheckResult


@pytest.fixture
def client(tmp_path, monkeypatch):
    path = tmp_path / "results.jsonl"
    rows = [
        {
            "name": "a",
            "url": "https://a.example",
            "timestamp": "t1",
            "status_code": 200,
            "latency_ms": 100.0,
            "ok": True,
            "error": None,
        },
        {
            "name": "a",
            "url": "https://a.example",
            "timestamp": "t2",
            "status_code": None,
            "latency_ms": None,
            "ok": False,
            "error": "boom",
        },
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    monkeypatch.setattr(api, "RESULTS_PATH", str(path))
    return TestClient(api.app)


def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_results_returns_saved_rows(client):
    response = client.get("/results")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_results_limit_returns_most_recent(client):
    response = client.get("/results?limit=1")

    assert len(response.json()) == 1
    assert response.json()[0]["timestamp"] == "t2"


def test_results_limit_zero_is_rejected(client):
    assert client.get("/results?limit=0").status_code == 422


def test_results_limit_must_be_a_number(client):
    assert client.get("/results?limit=abc").status_code == 422


def test_summary_matches_saved_data(client):
    response = client.get("/summary")

    assert response.json() == [
        {"name": "a", "checks": 2, "failures": 1, "avg_latency_ms": 100.0}
    ]


def test_unknown_path_returns_404(client):
    assert client.get("/nope").status_code == 404


def fake_check(target):
    return CheckResult(
        name=target.name,
        url=target.url,
        timestamp="t3",
        status_code=200,
        latency_ms=12.3,
        ok=True,
        error=None,
    )


def test_post_check_runs_and_saves_result(client, monkeypatch):
    monkeypatch.setattr(api, "check", fake_check)

    response = client.post("/check", json={"name": "new", "url": "https://new.example"})

    assert response.status_code == 200
    assert response.json()["name"] == "new"
    assert response.json()["ok"] is True
    assert len(client.get("/results").json()) == 3


def test_post_check_rejects_non_http_url(client):
    response = client.post("/check", json={"name": "bad", "url": "file:///etc/passwd"})

    assert response.status_code == 422


def test_post_check_rejects_missing_fields(client):
    assert client.post("/check", json={"name": "x"}).status_code == 422