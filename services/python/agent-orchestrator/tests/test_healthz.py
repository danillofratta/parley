from importlib.metadata import version

from fastapi.testclient import TestClient

from src.agent_orchestrator.bootstrap.app import create_app


def test_healthz_returns_ok_with_service_name_and_version() -> None:
    client = TestClient(create_app())

    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "agent-orchestrator",
        "version": version("agent-orchestrator"),
    }
