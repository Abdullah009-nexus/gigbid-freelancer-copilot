# GigBid Portfolio MCP Server

A read-only MCP stdio server for searching a freelancer's explicitly supplied skills and case-study
evidence. The default portfolio is empty so the server does not invent experience.

## Run from the repository

Install the GigBid project and launch the server:

```powershell
python -m pip install -e .
python -m mcp_servers.portfolio.server
```

The process speaks MCP over standard input/output and is intended to be started by an MCP-compatible
client. Do not run it in a terminal shared with unrelated commands using the same standard streams.

## Run with uvx from GitHub

With `uv` installed, run the project entry point directly from the public Git repository:

```powershell
uvx --from "git+https://github.com/Abdullah009-nexus/gigbid-freelancer-copilot" gigbid-portfolio-mcp
```

This installs the repository's pinned project dependencies in an isolated environment. The
repository's main branch must be reachable; pin a reviewed commit in the Git URL for reproducible
client configuration.

## Portfolio data

For a checkout, edit `data/portfolio.json` to add only verified facts and case studies. For an
installed `uvx` environment, set `GIGBID_PORTFOLIO_PATH` to an absolute path to the JSON file. The
file format is:

```json
{
  "skills": ["Python"],
  "case_studies": [
    {
      "id": "sample-project",
      "title": "Sample project",
      "summary": "A factual description of completed work.",
      "skills": ["Python"]
    }
  ]
}
```

Treat portfolio text as user-controlled input. The server exposes read-only search and lookup tools,
the `portfolio://case/{case_id}` resource, and a screening-question prompt. It does not submit
proposals or send messages.

## Current limits

This is an early Git-installable project entry point, not a separate PyPI release. External hosting,
authentication, tenant isolation, and a production vector-search index are not provided.
