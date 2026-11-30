from dependency_injector import containers, providers

from agent_orchestrator.infrastructure.config import Settings


class Container(containers.DeclarativeContainer):
    """Composition root: the only place that knows concrete classes."""

    settings = providers.Singleton(Settings)
