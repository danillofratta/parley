# Agent Orchestrator (Parley AI)

Python service of the **Agent** bounded context. During the Parley AI track
(2026-11-30 to 2027-02-21) it runs standalone: a chat API answers customers
with a LangGraph agent, RAG and MCP tools, serverless on AWS.
See [Parley AI track](../../../docs/parley-ai-track.md).

## Status

Skeleton (OC-AI-101): composition root and liveness endpoint. No slices yet.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/healthz` | Liveness: status, service name and version, without calling dependencies |

The health check stays cheap on purpose: the Lambda Web Adapter calls it on
every cold start (OC-AI-107). Dependency checks will get their own endpoint
if a deployment needs one.

## Layout

```
src/agent_orchestrator/
  domain/          seedwork (from .claude/skills/new-service/seedwork/python)
  features/        one folder per use case
  infrastructure/  config, http
  bootstrap/       container.py (dependency-injector), app.py (FastAPI factory)
tests/
```

## Run locally

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run uvicorn agent_orchestrator.bootstrap.app:create_app --factory --reload --port 8082
```

| Variable | Default |
| --- | --- |
| `SERVICE_NAME` | `agent-orchestrator` |
| `ENVIRONMENT` | `local` |

## Quality checks

```
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run lint-imports
```

import-linter enforces the dependency rule (bootstrap > features >
infrastructure > domain) and keeps the domain on the standard library.
The only exception is `uuid6`, a UUID v7 backport until Python 3.14.
