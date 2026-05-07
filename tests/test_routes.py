import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.core.database import SessionLocal, create_tables, engine
from src.core.base import Base


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    create_tables()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    # disable K8s for all route tests
    app.state.k8s = type("FakeK8s", (), {
        "available": False,
        "get_pods": lambda self, ns: [],
        "get_k8s_deployments": lambda self, ns: [],
        "cluster_summary": lambda self: {"connected": False},
    })()
    with TestClient(app) as c:
        yield c


def test_health(client):
    assert client.get("/health").status_code == 200


def test_register_and_list_service(client):
    resp = client.post("/services/", json={
        "name": "Auth Service", "team": "platform", "language": "Go",
    })
    assert resp.status_code == 201
    svc_id = resp.json()["id"]

    listing = client.get("/services/").json()
    assert any(s["id"] == svc_id for s in listing)


def test_get_service_not_found(client):
    assert client.get("/services/nonexistent").status_code == 404


def test_update_service(client):
    svc_id = client.post("/services/", json={"name": "Old Name", "team": "a"}).json()["id"]
    updated = client.put(f"/services/{svc_id}", json={"name": "New Name"}).json()
    assert updated["name"] == "New Name"


def test_trigger_deployment(client):
    svc_id = client.post("/services/", json={"name": "Svc", "team": "t"}).json()["id"]
    dep = client.post(f"/services/{svc_id}/deploy", json={
        "version": "v1.0.0", "environment": "staging",
    }).json()
    assert dep["status"] == "pending"
    assert dep["version"] == "v1.0.0"


def test_update_deployment_status(client):
    svc_id = client.post("/services/", json={"name": "Svc", "team": "t"}).json()["id"]
    dep_id = client.post(f"/services/{svc_id}/deploy", json={
        "version": "v2.0.0", "environment": "production",
    }).json()["id"]

    updated = client.patch(f"/deployments/{dep_id}/status", json={"status": "succeeded"}).json()
    assert updated["status"] == "succeeded"
    assert updated["completed_at"] is not None


def test_set_and_get_config(client):
    svc_id = client.post("/services/", json={"name": "Cfg Svc", "team": "ops"}).json()["id"]
    client.put(f"/services/{svc_id}/config/production", json={
        "configs": {"LOG_LEVEL": "INFO", "TIMEOUT": "30"}
    })
    cfg = client.get(f"/services/{svc_id}/config/production").json()
    assert cfg["configs"]["LOG_LEVEL"] == "INFO"
    assert cfg["configs"]["TIMEOUT"] == "30"


def test_delete_service(client):
    svc_id = client.post("/services/", json={"name": "Del Svc", "team": "t"}).json()["id"]
    assert client.delete(f"/services/{svc_id}").status_code == 204
    assert client.get(f"/services/{svc_id}").status_code == 404
