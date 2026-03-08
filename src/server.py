"""MCP Server entry point — registers all tools with FastMCP.

Run with:  ee-mcp-server                 (if installed)
       or: python -m server              (dev mode)
       or: mcp run src/server.py         (mcp CLI)
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from config import get_settings
from logging_config import get_logger, setup_logging
from schemas import (
    DnsLookupInput,
    GitHubListReposInput,
    GitHubReadFileInput,
    GitHubSearchIssuesInput,
    HealthCheckInput,
    KubectlGetInput,
    SystemInfoInput,
    WebFetchInput,
)
from tools.dns_lookup import dns_lookup
from tools.github import github_list_repos, github_read_file, github_search_issues
from tools.health_check import health_check
from tools.kubectl import kubectl_get
from tools.system_info import system_info
from tools.web_fetch import web_fetch

# ── Bootstrap ────────────────────────────────────────────────────────────────

settings = get_settings()
setup_logging(json_output=settings.log_json)
log = get_logger("server")

mcp = FastMCP(
    name=settings.server_name,
)


# ── Tool Registration ───────────────────────────────────────────────────────
# Each tool:  validate input → call implementation → return ToolResponse.model_dump()


@mcp.tool(description="Read a file from a GitHub repository. Works without GITHUB_TOKEN (rate-limited to 60 req/hr).")
async def tool_github_read_file(repo: str, path: str, branch: str = "main") -> dict:
    inp = GitHubReadFileInput(repo=repo, path=path, branch=branch)
    resp = await github_read_file(inp)
    return resp.model_dump()


@mcp.tool(description="List public repositories for a GitHub user or organisation.")
async def tool_github_list_repos(owner: str, per_page: int = 10) -> dict:
    inp = GitHubListReposInput(owner=owner, per_page=per_page)
    resp = await github_list_repos(inp)
    return resp.model_dump()


@mcp.tool(description="Search issues in a GitHub repository. Supports state filter (open/closed/all).")
async def tool_github_search_issues(repo: str, query: str = "", state: str = "open", per_page: int = 10) -> dict:
    inp = GitHubSearchIssuesInput(repo=repo, query=query, state=state, per_page=per_page)
    resp = await github_search_issues(inp)
    return resp.model_dump()


@mcp.tool(description="Fetch content from a URL. HTML is stripped to plain text. Returns up to max_length characters.")
async def tool_web_fetch(url: str, timeout_seconds: int = 15, max_length: int = 50000) -> dict:
    inp = WebFetchInput(url=url, timeout_seconds=timeout_seconds, max_length=max_length)
    resp = await web_fetch(inp)
    return resp.model_dump()


@mcp.tool(description="Perform a DNS lookup. Supports A, AAAA, MX, TXT, CNAME, NS, SOA record types.")
async def tool_dns_lookup(hostname: str, record_type: str = "A") -> dict:
    inp = DnsLookupInput(hostname=hostname, record_type=record_type)
    resp = await dns_lookup(inp)
    return resp.model_dump()


@mcp.tool(description="Check if a URL endpoint is reachable and returns the expected HTTP status code.")
async def tool_health_check(url: str, timeout_seconds: int = 10, expected_status: int = 200) -> dict:
    inp = HealthCheckInput(url=url, timeout_seconds=timeout_seconds, expected_status=expected_status)
    resp = await health_check(inp)
    return resp.model_dump()


@mcp.tool(description="Get system information: OS, Python version, architecture, CPU count.")
async def tool_system_info(include_env: bool = False) -> dict:
    inp = SystemInfoInput(include_env=include_env)
    resp = await system_info(inp)
    return resp.model_dump()


@mcp.tool(description="Run a read-only kubectl get command. Returns JSON/YAML output. Requires kubectl in PATH.")
async def tool_kubectl_get(
    resource: str,
    namespace: str = "default",
    output_format: str = "json",
    label_selector: str = "",
) -> dict:
    inp = KubectlGetInput(resource=resource, namespace=namespace, output_format=output_format, label_selector=label_selector)
    resp = await kubectl_get(inp)
    return resp.model_dump()


# ── Entry Point ──────────────────────────────────────────────────────────────


def main() -> None:
    """Run the MCP server via stdio transport."""
    log.info("starting", server=settings.server_name, version=settings.server_version, tools=8)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
