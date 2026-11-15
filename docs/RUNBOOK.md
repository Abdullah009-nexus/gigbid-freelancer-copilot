# Local runbook

## Start the application

Use the PowerShell commands in the repository `README.md`. The API listens on loopback port 8000 and
the Vite development server on loopback port 5173. No credentials or external services are needed.

## Health and degraded behavior

- `GET http://localhost:8000/api/health` reports the local-demo mode.
- If the API is unavailable, the web app shows a marketplace-unavailable state and an error with a
  retry action.
- Proposal submission and client messaging are disabled in this build. MCP non-dry-run calls fail
  closed when no approved marketplace integration is configured.

## Reset local demo state

Stop the API, then remove only `data/gigbid.db`. The next API start recreates the schema and fictional
seed listings. Do not remove any other files under `data/`.

## Known operational gaps

Postgres, Redis, worker scheduling, external marketplace credentials, tracing, production hosting,
and container startup are not connected in this initial runnable slice.
