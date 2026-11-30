from importlib.metadata import version

from fastapi import FastAPI

from agent_orchestrator.bootstrap.container import Container
from agent_orchestrator.infrastructure.http.health import build_health_router


def create_app(container: Container | None = None) -> FastAPI:
    """Build the FastAPI app.

    Run with: uvicorn agent_orchestrator.bootstrap.app:create_app --factory
    """
    container = container or Container()
    settings = container.settings()
    service_version = version("agent-orchestrator")

    app = FastAPI(title="Parley AI", version=service_version)
    app.include_router(build_health_router(settings.service_name, service_version))
    return app
