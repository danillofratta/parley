# ADR-0015: Build the agent service standalone first

- Status: Accepted
- Date: 2026-11-30

## Context

Release 1 delivers AI only after four services and Kafka are in place. Today
only the Channel Gateway exists; Conversations, the Outbound Dispatcher and
the Agent Orchestrator are still empty.

The Parley AI track has a 12-week window, and hosting must cost at most
US$ 5 per month. That rules out always-on infrastructure such as Amazon MSK,
RDS and EKS.

Most of the value, and most of the risk, is in the AI layer: RAG, MCP tools,
evals and guardrails.

## Options

### Option A: Follow the Release 1 order

- Pros: the complete event-driven architecture from the start.
- Cons: the AI layer arrives last; managed Kafka, RDS and EKS do not fit the budget.

### Option B: Build the agent service standalone, with an HTTP entry point

- Pros: fast feedback on the AI layer; runs serverless within the budget; the
  slices stay valid when Kafka arrives.
- Cons: temporary simplifications (see Consequences); a chat endpoint stands
  in for the channels.

### Option C: A separate repository for the AI layer

- Pros: more freedom to experiment.
- Cons: loses the reference-architecture story and splits the code base in two.

### Option D: A walking skeleton across all four services

- Pros: proves the integration end to end early.
- Cons: four stacks to build in 12 weeks; still needs Kafka, so it does not
  fit the budget once deployed.

## Decision

We choose option B. With vertical slices the entry point is replaceable: the
slice that receives HTTP requests today will also get a Kafka consumer later,
without changing the use case.

## Consequences

- Positive: fast feedback and a cheap serverless deployment.
- Negative: `docs/requirements.md` and `docs/parley-ai-track.md` will differ
  until 2027-02-21.
- To keep the later Kafka integration a pure mapping, commands carry the
  fields of `ConversationUpdated.v1` (`message_id`, `tenant_id`,
  `conversation_key`) from day one.
- Simplifications compared with production:
  - Until Conversations exists, the agent itself decides the handoff; this
    decision moves back to Conversations later.
  - There is no Outbox or Inbox until the service publishes or consumes events.
- Revisit when the track ends: add the Kafka consumer and supersede the
  handoff part of this ADR.
