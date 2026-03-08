"""Pydantic v2 schemas for all tool inputs and outputs.

Every tool has:
  - Input schema  (validated before execution)
  - Output schema (ToolResponse — unified envelope for all tools)
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


# ── Universal Output Envelope ────────────────────────────────────────────────


class ToolResponse(BaseModel):
    """Unified response schema returned by every tool."""

    tool: str = Field(description="Name of the tool that produced this response")
    success: bool = Field(description="Whether the tool executed successfully")
    result: dict[str, Any] = Field(default_factory=dict, description="Tool-specific result payload")
    error: str | None = Field(default=None, description="Error message if success=False")
    duration_ms: float = Field(description="Execution time in milliseconds")


# ── GitHub Tool Schemas ──────────────────────────────────────────────────────


class GitHubReadFileInput(BaseModel):
    """Read a file from a GitHub repository."""

    repo: str = Field(description="Owner/repo, e.g. 'microsoft/vscode'")
    path: str = Field(description="File path within the repo, e.g. 'src/main.ts'")
    branch: str = Field(default="main", description="Branch name")


class GitHubListReposInput(BaseModel):
    """List public repositories for a GitHub user or org."""

    owner: str = Field(description="GitHub username or org name")
    per_page: int = Field(default=10, ge=1, le=100, description="Results per page")


class GitHubSearchIssuesInput(BaseModel):
    """Search issues in a GitHub repository."""

    repo: str = Field(description="Owner/repo, e.g. 'microsoft/vscode'")
    query: str = Field(default="", description="Search query within the repo's issues")
    state: str = Field(default="open", pattern="^(open|closed|all)$", description="Issue state filter")
    per_page: int = Field(default=10, ge=1, le=100, description="Results per page")


# ── Web Fetch Tool Schema ───────────────────────────────────────────────────


class WebFetchInput(BaseModel):
    """Fetch content from a URL."""

    url: str = Field(description="URL to fetch")
    timeout_seconds: int = Field(default=15, ge=1, le=60, description="Request timeout")
    max_length: int = Field(default=50_000, ge=1000, le=500_000, description="Max response chars to return")


# ── DNS Lookup Tool Schema ──────────────────────────────────────────────────


class DnsLookupInput(BaseModel):
    """Perform a DNS lookup."""

    hostname: str = Field(description="Hostname to resolve, e.g. 'github.com'")
    record_type: str = Field(default="A", pattern="^(A|AAAA|MX|TXT|CNAME|NS|SOA)$", description="DNS record type")


# ── Health Check Tool Schema ────────────────────────────────────────────────


class HealthCheckInput(BaseModel):
    """Check if a URL endpoint is reachable."""

    url: str = Field(description="URL to check")
    timeout_seconds: int = Field(default=10, ge=1, le=30, description="Request timeout")
    expected_status: int = Field(default=200, description="Expected HTTP status code")


# ── System Info Tool Schema ─────────────────────────────────────────────────


class SystemInfoInput(BaseModel):
    """Get system information. No required fields — just call it."""

    include_env: bool = Field(default=False, description="Include environment variable names (not values)")


# ── Kubernetes Tool Schema ──────────────────────────────────────────────────


class KubectlGetInput(BaseModel):
    """Run a read-only kubectl get command."""

    resource: str = Field(description="Resource type, e.g. 'pods', 'services', 'deployments'")
    namespace: str = Field(default="default", description="Kubernetes namespace")
    output_format: str = Field(default="json", pattern="^(json|yaml|wide|name)$", description="Output format")
    label_selector: str = Field(default="", description="Label selector, e.g. 'app=nginx'")
