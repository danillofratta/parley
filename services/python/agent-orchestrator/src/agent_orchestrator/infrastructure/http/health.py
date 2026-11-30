from fastapi import APIRouter
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


def build_health_router(service_name: str, service_version: str) -> APIRouter:
    """Liveness probe: answers without calling any dependency, so it stays fast."""
    router = APIRouter()

    @router.get("/healthz")
    async def healthz() -> HealthResponse:
        return HealthResponse(status="ok", service=service_name, version=service_version)

    return router
