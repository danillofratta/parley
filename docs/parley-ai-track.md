# Parley AI track

From 2026-11-30 to 2027-02-21, Parley develops only its Agent bounded context, called "Parley AI": the Python service in `services/python/agent-orchestrator`, built to a production standard and run serverless for under US$ 5/month. Go, .NET and Kafka work is paused; the Channel Gateway stays as built. During the track, this document wins when it conflicts with [requirements](requirements.md).

## Scope

- One service: `services/python/agent-orchestrator`, with RAG, MCP tools, evals, guardrails and a fine-tuned router.
- Entry point: a FastAPI chat endpoint plus a minimal web chat page stand in for the channels.
- Clouds: AWS first, then the same container image on Azure.
- Hosting budget: at most US$ 5/month. The service is idle most of the time, so everything deployed must cost close to zero when idle.

## What changes versus the requirements

| Topic | Requirements (Release 1) | Parley AI track | Reason / trade-off |
| --- | --- | --- | --- |
| Entry point | Kafka consumer of `ConversationUpdated.v1` | FastAPI chat endpoint; the Kafka consumer comes back later as a second entry point to the same slice | Vertical slices make the transport replaceable; the use case does not change |
| Runtime | EKS / AKS with shared Helm charts | AWS Lambda (container image + Lambda Web Adapter) behind a Function URL with response streaming; Azure Container Apps scaled to zero | Pay per use. Fargate + ALB + public IPs cost about US$ 45/month idle. The same image runs locally and on Fargate if traffic justifies it; Kubernetes returns with the other services |
| LLM | Groq through LangChain | Bedrock Nova 2 Lite in AWS, Groq for local development, Claude Haiku for comparisons, Azure OpenAI on Azure; same `LLM_PROVIDER` / `LLM_MODEL` switch | Cheapest capable default, about US$ 0.002 per test message |
| State | PostgreSQL per service | DynamoDB on-demand for conversation memory; S3 for documents | No idle cost. PostgreSQL returns for inbox/outbox with Kafka |
| Vector store | pgvector later | S3 Vectors (dense) + BM25 in process over the tenant's small corpus, fused with Reciprocal Rank Fusion | Pay per use. Simplification: at scale, hybrid search moves to OpenSearch |
| RAG | Later | Sprint 2 | Core capability of a support agent |
| MCP | .NET Conversations server + Python client (Release 1.2) | Python MCP server with order and ticket tools (a mock tenant backend), stateless streamable HTTP; .NET server later | MCP end to end inside the track |
| Handoff decision | Conversations (.NET) approves or hands off; the agent only proposes | Agent-side handoff state machine decides | Simplification: when Conversations exists, the agent goes back to proposing (`HandoffRequested`) |
| Observability | OpenTelemetry + Jaeger | LangSmith for LLM traces, datasets and evals; structured JSON logs and alarms in CloudWatch | LLM-level visibility from day one. OTel to Jaeger returns with the other services |
| Evals and guardrails | Not in Release 1 | Sprints 4 and 5 | A non-deterministic system needs measured quality and defenses |
| Fine-tuning | Not planned | Fine-tuned intent router compared with prompting on the same golden set | Measures fine-tuning vs prompting vs RAG on a real system |
| Cost guardrails (OC-705) | Release 1.1 | Sprint 1, with an automatic kill switch | The budget is a requirement |

The rules in [CLAUDE.md](../CLAUDE.md) still apply: DDD + CQRS + vertical slices, one file per role, no mediator, constructor DI, LLM only through `infrastructure/llm.py`, `tenantId` everywhere, no personal data in logs. Outbox and Inbox rules apply again when the Kafka entry point returns.

## Production standard

A sprint is done only when its delivery meets all of these in the cloud, not only locally.

- HTTPS through the Lambda Function URL; per-tenant API key checked before any LLM call; `tenantId` on every request, trace and log line.
- Every request traced in LangSmith, tagged with tenant, model, prompt version and cloud; personal data masked before it leaves the service.
- Structured JSON logs in CloudWatch carrying the trace id; alarms on error rate and p95 latency.
- Prompts versioned in the repository; the prompt version recorded on each trace.
- GitHub Actions CI: ruff, mypy, pytest, `terraform plan`; eval gate from sprint 4; deploy through GitHub OIDC, no long-lived cloud keys.
- Monthly cost under US$ 5 with the guardrails below active; cost per conversation reported.
- An ADR for each decision; a runbook in the service README (deploy, roll back, find a conversation's trace, recover from the kill switch).

## Cost budget: US$ 5/month

Estimates for us-east-1 with light manual testing:

| Item | Monthly estimate |
| --- | --- |
| Idle infrastructure: Lambda (always-free tier), Function URL, DynamoDB on-demand, S3, S3 Vectors, ECR image, CloudWatch with short retention, Parameter Store, Terraform state in S3 | ≤ US$ 0.50 |
| Bedrock Nova 2 Lite for manual testing (500–800 messages of ~4k input / 400 output tokens) | US$ 1–2 |
| Evals in CI (golden set of ~30 cases plus an LLM judge, only when agent code or prompts change) | US$ 1–1.50 |
| Headroom | ~US$ 1 |

Guardrails:

- AWS Budget of US$ 5/month with alerts at 50% and 80%, actual and forecast.
- Budget action at 100% attaches an IAM deny policy for `bedrock:InvokeModel*` to the Lambda role. Billing data arrives hours late, so this is a backstop.
- Daily token cap in the application, counted in DynamoDB; above it the agent answers with a handoff message instead of calling the LLM.
- Lambda reserved concurrency of 2; the API key is validated before any LLM call.
- CloudWatch log retention of 7 days; ECR lifecycle keeps the last 3 images; LangSmith trace cap.
- Load tests run against a fake LLM provider (`LLM_PROVIDER=fake`), never against Bedrock.

Never create resources billed per hour while idle: ALB, NAT Gateway, a running Fargate service, RDS, OpenSearch Serverless, Bedrock Provisioned Throughput. A Bedrock Knowledge Base uses S3 Vectors as its store.

## Roadmap

| Sprint | Dates | Build | Hand-written, no AI | AIP-C01 domain |
| --- | --- | --- | --- | --- |
| 1 Foundation | 30/11–13/12 | FastAPI + minimal LangGraph agent on Lambda behind a streaming Function URL; model layer (Bedrock Nova 2 Lite, Groq); LangSmith tracing with masking; JSON logs in CloudWatch; Terraform; GitHub Actions with OIDC; budget, alerts and kill switch | LLM client with retry and backoff | D1 Model integration, data and compliance |
| 2 RAG | 14/12–27/12 | S3 ingestion → configurable chunking → embeddings → S3 Vectors; BM25 + RRF; reranking; retrieval visible in traces; comparison with Bedrock Knowledge Bases on S3 Vectors | Chunker, Reciprocal Rank Fusion | D1 data and RAG |
| 3 Agent and MCP | 28/12–10/01 | MCP server (orders, tickets); multi-step flow with human handoff; memory in DynamoDB; same-day comparison with Bedrock AgentCore | Tool input validation, handoff state machine | D2 Implementation and integration |
| 4 Evals and operations | 11/01–24/01 | Golden set as a LangSmith dataset; RAGAS and LLM-as-judge experiments; eval gate in CI; online evals on sampled traces; cost and latency per conversation; prompt caching; fine-tuned intent router vs prompting | Eval runner | D5 Testing + D4 Efficiency |
| 5 Security | 25/01–07/02 | Bedrock Guardrails; PII redaction in traces and logs; prompt-injection suite; least-privilege IAM; rate limit; model fallback; k6 load test against a fake LLM | Rate limiter, PII redactor | D3 Security and governance |
| 6 Azure | 08/02–21/02 | Same image on Container Apps scaled to zero; Azure OpenAI; Azure AI Search Free tier; Terraform for both clouds; both clouds traced in one LangSmith project | Azure provider adapter | — |

Each sprint ends with an article.

## LangSmith notes

- Developer plan: 1 seat, 5k base traces per month, hard-capped until a card is added. Eval runs count as traces, so datasets stay small and online evals sample production traces.
- Base traces are kept 14 days; export what an article or eval needs.
- `LANGSMITH_HIDE_INPUTS` / `LANGSMITH_HIDE_OUTPUTS` hide everything; an anonymizer masks selected fields. Pydantic models bypass the anonymizer, so personal data is redacted at the slice boundary before it enters the graph.

## Working rules for AI assistants

- Stay inside `services/python/agent-orchestrator` until 2027-02-21. Work on Go, .NET or Kafka goes to the backlog.
- Hold every change to the production standard and the cost budget. State the idle and per-use cost of any cloud resource before creating it; reject anything billed per hour while idle unless the maintainer approves it.
- When the maintainer says a session is "no-AI", give hints and review, never code.
- Break each sprint into small daily stories (GitHub Issues with OC-style IDs).
- Every architecture decision becomes an ADR (`write-adr` skill).
- Tie each feature to the AIP-C01 domain it exercises.

## Planned ADRs

- 0007 LLM provider: Bedrock Nova 2 Lite in AWS, Groq locally, Claude Haiku for comparisons, Azure OpenAI on Azure, behind `LLM_PROVIDER` / `LLM_MODEL`
- 0015 Parley AI track: standalone Python service, HTTP entry point, agent-side handoff (simplification)
- 0016 Runtime: Lambda + streaming Function URL; Fargate or Kubernetes when traffic justifies it, with the break-even calculation
- 0017 Conversation memory: DynamoDB on-demand
- 0018 Observability: LangSmith for LLM traces and evals, CloudWatch for logs, metrics and alarms; PII masked before export
- 0019 Cost guardrails: US$ 5 budget, Bedrock kill switch, daily token cap, reserved concurrency

## Open decisions

- Knowledge base and tenant: a real small business (its FAQ as the knowledge base) or a public dataset behind the guardrails above.
- Where to train and serve the sprint 4 router: Bedrock Nova customization (monthly storage fee per custom model) or a LoRA trained in a free notebook and served as a small classifier inside the Lambda.
- With a real client in Brazil, region and cross-region inference become a data-residency (LGPD) decision.
