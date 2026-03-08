# ee-mcp-server

Enterprise MCP Server POC — Pydantic v2 schemas, real tools, structured logging.

## Architecture

```
src/
├── server.py           # FastMCP entry point — registers all tools
├── config.py           # pydantic-settings, loads from .env
├── schemas.py          # Pydantic v2 input/output schemas for ALL tools
├── logging_config.py   # structlog → structured JSON to stdout
└── tools/
    ├── github.py       # Read files, list repos, search issues (GitHub API)
    ├── web_fetch.py    # Fetch URL → stripped text
    ├── dns_lookup.py   # DNS resolution via dnspython
    ├── health_check.py # HTTP reachability check
    ├── system_info.py  # OS/Python/arch metadata
    └── kubectl.py      # Read-only kubectl get (with fallback)
```

## POC Rules

| Rule | Implementation |
|------|---------------|
| Pydantic v2 schemas for ALL I/O | `schemas.py` — every tool has Input + `ToolResponse` |
| No JWT auth | None |
| No RBAC | None |
| No database for audit logs | structlog → structured JSON to stdout |
| All tools have fallbacks | GitHub works unauthenticated; kubectl checks PATH first |
| Config via .env only | `pydantic-settings` + `.env` |
| Every tool works e2e | No mocks, no stubs — real HTTP, real DNS, real kubectl |

## Quick Start

```bash
cd ee-mcp-server

# Create venv and install
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Copy and optionally edit config
cp .env.example .env

# Run the server (stdio transport for MCP clients)
ee-mcp-server
```

## Tools (8 total)

| Tool | Description | Requires Credentials? |
|------|-------------|----------------------|
| `tool_github_read_file` | Read a file from a GitHub repo | No (60 req/hr without token) |
| `tool_github_list_repos` | List repos for a user/org | No |
| `tool_github_search_issues` | Search issues in a repo | No |
| `tool_web_fetch` | Fetch URL content (HTML → text) | No |
| `tool_dns_lookup` | DNS resolution (A/AAAA/MX/TXT/...) | No |
| `tool_health_check` | HTTP reachability check | No |
| `tool_system_info` | OS/Python/arch metadata | No |
| `tool_kubectl_get` | Read-only kubectl get | No (needs kubectl in PATH) |

## VS Code / Claude Desktop Integration

Add to your MCP client config:

```json
{
  "mcpServers": {
    "ee-mcp-server": {
      "command": "/path/to/ee-mcp-server/.venv/bin/ee-mcp-server"
    }
  }
}
```

## Schema Contract

Every tool returns:

```python
class ToolResponse(BaseModel):
    tool: str              # "github_read_file", "dns_lookup", etc.
    success: bool          # True if tool executed without errors
    result: dict[str, Any] # Tool-specific payload
    error: str | None      # Error message if success=False
    duration_ms: float     # Execution time in milliseconds
```

This schema is the upgrade path to enterprise — schemas stay, everything else gets added on top.