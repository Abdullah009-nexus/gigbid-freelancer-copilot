# Tool inventory

| Tool | Server | Access | Auth | Trust rationale |
|---|---|---|---|---|
| `search_evidence`, `get_case_study`, `list_skills` | Portfolio MCP | Read | Local process | Reads only explicit `data/portfolio.json` evidence; it starts empty so no experience is invented. |
| `search_jobs`, `get_job`, `get_client_history`, `get_connects_balance`, `list_messages` | Marketplace MCP | Read | Local demo; no external account | Reads fictional demo listings; history/messages are empty and balance is labeled demo-only. |
| `create_proposal_draft` | Marketplace MCP | Local draft write | Idempotency key required | Dry-run is the default; saved drafts stay in SQLite and are never submitted. |
| `submit_proposal`, `send_message` | Marketplace MCP | External write (disabled) | Not configured | Dry-run previews are available; non-dry-run calls fail closed. |
| `free_busy_slots`, `create_tentative_interview_hold`, `create_email_draft` | Workspace MCP | Local mock | Local process; idempotency key on writes | Mock slots and in-memory drafts/holds never touch a calendar or email account. |

MCP tools are implemented with the official Python SDK and can be launched as stdio servers with
`python -m mcp_servers.portfolio.server`, `python -m mcp_servers.marketplace.server`, or
`python -m mcp_servers.workspace.server`. Bearer-token HTTP transport, per-user authorization,
append-only audit records, external OAuth, and the official Upwork/GitHub MCP dependencies remain
unimplemented.

MCP server registrations and external tool dependencies are planned but not yet connected.
