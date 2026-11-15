# GigBid — Freelancer Copilot

GigBid is a local-first freelancer copilot for reviewing work opportunities and preparing proposal drafts. This repository currently contains a functional **demo MVP**: it runs with fictional job listings, a local SQLite database, and no external account or paid model.

> **Safety and project status:** this MVP does not connect to a real marketplace. Approving a proposal only changes its local status; it does not send anything to a client. Live submissions and messages are intentionally disabled.

## Current project update

| Area | Status |
|---|---|
| React + TypeScript job discovery and proposal review UI | Working locally |
| FastAPI API and SQLite demo persistence | Working locally |
| Portfolio, Marketplace, and Workspace MCP tool servers | Implemented; demo/local data only |
| Proposal save retries | Idempotent for a matching request key and payload |
| External proposal submission and client messaging | Disabled; fail closed |
| GigSim, Upwork OAuth, and third-party MCP integrations | Not connected |
| LangGraph agent orchestration, RAG, and claim verification | Planned; not implemented |
| Authentication, durable workers, production deployment, and tracing | Planned; not implemented |
| Test, lint, frontend build, and dependency checks | Passing locally |

The GigSim starter kit was not present when this project was created. Its adapter boundary is isolated, but an actual simulator connection requires its documented API contract and credentials. See [the architecture overview](docs/ARCHITECTURE.md), [tool inventory](docs/TOOLS.md), [data card](docs/DATA_CARD.md), and [runbook](docs/RUNBOOK.md).

## Submission documents

- [AI usage disclosure](docs/AI_USAGE.md)
- [Interim R&D and implementation report (Markdown)](docs/submission/RD_REPORT.md)
- [Portfolio MCP server usage and `uvx` install instructions](mcp_servers/portfolio/README.md)

The attached PDF is an interim status report, not a completed R&D report with experimental results. There is no deployed application URL or reviewer login for this MVP.

## Features in the demo

- Browse, search, and filter fictional marketplace opportunities.
- Review example fit and risk signals, including a high-risk listing warning.
- Generate an editable proposal template using only the selected job brief.
- Save a draft locally and approve it locally for review.
- Inspect the typed API through FastAPI's OpenAPI page.
- Launch three local MCP stdio servers for portfolio, marketplace, and workspace tools.

Portfolio data starts empty, so the app does not claim experience that has not been supplied. Workspace actions are local mocks; they do not access a calendar or email account.

## Run locally

Requirements: Python 3.11+ and Node.js 20+. On Windows, use PowerShell.

### Start the API

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn apps.api.main:app --reload
```

### Start the web app

In a second terminal:

```powershell
cd apps\web
npm ci
npm run dev
```

Open `http://localhost:5173`. The API is available at `http://localhost:8000`; interactive API docs are at `http://localhost:8000/docs`.

No API keys are needed for demo mode. Copy `.env.example` to `.env` only if you need to customize local settings; never commit `.env`.

The API creates `data/gigbid.db` and seeds fictional listings on first run. To reset the demo, stop the API and delete only that database file.

### Run an MCP server

From the repository root, start the desired server in its own terminal:

```powershell
python -m mcp_servers.portfolio.server
python -m mcp_servers.marketplace.server
python -m mcp_servers.workspace.server
```

These are local stdio MCP servers. HTTP transport, per-user authentication, and external tool providers are not configured yet.

The Portfolio MCP server also has a [standalone usage guide](mcp_servers/portfolio/README.md) with a `uvx` command that installs from this repository's public GitHub URL.

## Development checks

Run from the repository root:

```powershell
python -m pytest
python -m ruff check apps agent mcp_servers tests evals
python -m evals.runners.smoke
```

Run the frontend production build and dependency audit:

```powershell
cd apps\web
npm ci
npm run build
npm audit
```

Continuous integration runs the Python tests and lint checks plus the frontend build and dependency audit.

## Project structure

```text
apps/api/           FastAPI endpoints, Pydantic schemas, local SQLite persistence
apps/web/           React + TypeScript application
agent/              Model profile configuration and proposal prompt
mcp_servers/        Portfolio, Marketplace, and Workspace MCP servers
data/               Empty portfolio starter data; generated database is ignored
evals/              Demo-data smoke check
tests/              API and MCP tool tests
docs/               Architecture, tools, data card, and local runbook
infra/              Reserved for container and deployment configuration
```

## Roadmap

1. Integrate the supplied GigSim starter kit behind the marketplace adapter and add adapter contract tests.
2. Add grounded portfolio ingestion and interchangeable RAG variants with claim-level verification.
3. Implement LangGraph job/conversation flows, parallel job analysis, durable checkpoints, and approval interrupts.
4. Add authentication, tenant isolation, audit/tracing, background scheduling, and production deployment.
5. Evaluate retrieval, decision quality, safety, and latency on an appropriate labeled dataset before reporting performance.

No live-marketplace accuracy or performance results are claimed by this demo.
