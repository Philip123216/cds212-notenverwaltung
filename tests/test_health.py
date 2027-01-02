from prometheus_client import CollectorRegistry

from app import create_app


def test_health_reports_ok(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_ready_reports_ready(client):
    res = client.get("/ready")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ready"


def test_storage_outage_affects_readiness_only(app, client):
    class BrokenRepository:
        def healthy(self):
            return False

    app.extensions["repository"] = BrokenRepository()
    assert client.get("/ready").status_code == 503
    assert client.get("/health").status_code == 200
    assert client.get("/metrics").status_code == 200


def test_quickstart_exposes_version_and_request_metrics(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("APP_VERSION", "demo-42")
    client = create_app(registry=CollectorRegistry()).test_client()

    assert client.get("/health").get_json()["version"] == "demo-42"
    assert client.get("/ready").status_code == 200
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert b'notenverwaltung_info{version="demo-42"} 1.0' in metrics.data
    assert b"flask_http_request_total{" in metrics.data
    assert b"flask_http_request_duration_seconds_bucket{" in metrics.data
