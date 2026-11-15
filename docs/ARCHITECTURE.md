# Architecture

## Current runnable slice

```text
React + TypeScript (apps/web) ── HTTP/JSON ── FastAPI (apps/api) ── SQLite (data/gigbid.db)
                                                       └── fictional demo listings
```

The API owns persistence and validation. The web app only talks to the API. Proposal creation is
idempotent by request key; approval changes a draft's local state only. It never submits to a real
marketplace.

The current demo listings and scoring fields are synthetic seed data in `apps/api/db.py`; they are not
retrieved from Upwork or another live service. The provided GigSim starter kit was not present in the
workspace, so integration is intentionally not fabricated.

## Planned boundaries

- `agent/`: typed graph state, handoffs, node functions, prompts, and promotion-only memory.
- `rag/`: ingestion, interchangeable retrieval variants, and claim verification.
- `mcp_servers/`: portfolio, marketplace, and workspace MCP tool servers.
- `worker/`: scheduled, idempotent background work.
- `apps/api/`: HTTP contract and streaming layer; it should not contain prompts or model-specific logic.

Persistent application state, execution traces, and promoted long-term memory must remain separate.
No live submission or message send may occur without a human approval interrupt.
