"""GitHub tools — read files, list repos, search issues.

Works without GITHUB_TOKEN (unauthenticated, 60 req/hr rate limit).
With token: 5000 req/hr.
"""

from __future__ import annotations

import time

import httpx

from config import get_settings
from logging_config import get_logger
from schemas import (
    GitHubListReposInput,
    GitHubReadFileInput,
    GitHubSearchIssuesInput,
    ToolResponse,
)

log = get_logger("tools.github")


def _headers() -> dict[str, str]:
    settings = get_settings()
    h = {"Accept": "application/vnd.github.v3+json", "User-Agent": "ee-mcp-server"}
    if settings.github_token:
        h["Authorization"] = f"Bearer {settings.github_token}"
    return h


async def github_read_file(inp: GitHubReadFileInput) -> ToolResponse:
    """Read a file from a GitHub repository via the Contents API."""
    start = time.perf_counter()
    settings = get_settings()
    url = f"{settings.github_api_base}/repos/{inp.repo}/contents/{inp.path}?ref={inp.branch}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url, headers=_headers())
            resp.raise_for_status()
            data = resp.json()

        # The API returns base64-encoded content for files
        import base64

        content = ""
        if isinstance(data, dict) and data.get("content"):
            content = base64.b64decode(data["content"]).decode("utf-8", errors="replace")

        duration = (time.perf_counter() - start) * 1000
        log.info("github_read_file", repo=inp.repo, path=inp.path, size=len(content))
        return ToolResponse(
            tool="github_read_file",
            success=True,
            result={
                "repo": inp.repo,
                "path": inp.path,
                "branch": inp.branch,
                "sha": data.get("sha", ""),
                "size": data.get("size", 0),
                "content": content[:50_000],  # cap at 50k chars
            },
            duration_ms=round(duration, 2),
        )
    except httpx.HTTPStatusError as e:
        duration = (time.perf_counter() - start) * 1000
        msg = f"GitHub API {e.response.status_code}: {e.response.text[:200]}"
        log.warning("github_read_file_failed", error=msg, repo=inp.repo)
        return ToolResponse(tool="github_read_file", success=False, error=msg, duration_ms=round(duration, 2))
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("github_read_file_error", error=str(e))
        return ToolResponse(tool="github_read_file", success=False, error=str(e), duration_ms=round(duration, 2))


async def github_list_repos(inp: GitHubListReposInput) -> ToolResponse:
    """List public repositories for a GitHub user or org."""
    start = time.perf_counter()
    settings = get_settings()
    url = f"{settings.github_api_base}/users/{inp.owner}/repos?per_page={inp.per_page}&sort=updated"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url, headers=_headers())
            resp.raise_for_status()
            repos = resp.json()

        items = [
            {
                "name": r["name"],
                "full_name": r["full_name"],
                "description": r.get("description", ""),
                "stars": r.get("stargazers_count", 0),
                "language": r.get("language", ""),
                "updated_at": r.get("updated_at", ""),
                "html_url": r.get("html_url", ""),
            }
            for r in repos
            if isinstance(r, dict)
        ]

        duration = (time.perf_counter() - start) * 1000
        log.info("github_list_repos", owner=inp.owner, count=len(items))
        return ToolResponse(
            tool="github_list_repos",
            success=True,
            result={"owner": inp.owner, "count": len(items), "repos": items},
            duration_ms=round(duration, 2),
        )
    except httpx.HTTPStatusError as e:
        duration = (time.perf_counter() - start) * 1000
        msg = f"GitHub API {e.response.status_code}: {e.response.text[:200]}"
        log.warning("github_list_repos_failed", error=msg)
        return ToolResponse(tool="github_list_repos", success=False, error=msg, duration_ms=round(duration, 2))
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("github_list_repos_error", error=str(e))
        return ToolResponse(tool="github_list_repos", success=False, error=str(e), duration_ms=round(duration, 2))


async def github_search_issues(inp: GitHubSearchIssuesInput) -> ToolResponse:
    """Search issues in a GitHub repository."""
    start = time.perf_counter()
    settings = get_settings()

    q = f"repo:{inp.repo}"
    if inp.query:
        q += f" {inp.query}"
    if inp.state != "all":
        q += f" state:{inp.state}"

    url = f"{settings.github_api_base}/search/issues?q={q}&per_page={inp.per_page}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url, headers=_headers())
            resp.raise_for_status()
            data = resp.json()

        items = [
            {
                "number": i["number"],
                "title": i["title"],
                "state": i["state"],
                "created_at": i.get("created_at", ""),
                "labels": [lbl["name"] for lbl in i.get("labels", [])],
                "html_url": i.get("html_url", ""),
            }
            for i in data.get("items", [])
        ]

        duration = (time.perf_counter() - start) * 1000
        log.info("github_search_issues", repo=inp.repo, total=data.get("total_count", 0))
        return ToolResponse(
            tool="github_search_issues",
            success=True,
            result={"repo": inp.repo, "total_count": data.get("total_count", 0), "issues": items},
            duration_ms=round(duration, 2),
        )
    except httpx.HTTPStatusError as e:
        duration = (time.perf_counter() - start) * 1000
        msg = f"GitHub API {e.response.status_code}: {e.response.text[:200]}"
        log.warning("github_search_issues_failed", error=msg)
        return ToolResponse(tool="github_search_issues", success=False, error=msg, duration_ms=round(duration, 2))
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("github_search_issues_error", error=str(e))
        return ToolResponse(tool="github_search_issues", success=False, error=str(e), duration_ms=round(duration, 2))
