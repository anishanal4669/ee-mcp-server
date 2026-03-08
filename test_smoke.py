"""Quick smoke test for all tools."""

import asyncio

from logging_config import setup_logging
from schemas import (
    DnsLookupInput,
    GitHubListReposInput,
    HealthCheckInput,
    KubectlGetInput,
    SystemInfoInput,
    WebFetchInput,
)
from tools.dns_lookup import dns_lookup
from tools.github import github_list_repos
from tools.health_check import health_check
from tools.kubectl import kubectl_get
from tools.system_info import system_info
from tools.web_fetch import web_fetch

setup_logging(json_output=False)


async def main():
    print("=== system_info ===")
    r = await system_info(SystemInfoInput())
    print(f"  success={r.success}  platform={r.result.get('platform')}")

    print("=== dns_lookup ===")
    r = await dns_lookup(DnsLookupInput(hostname="github.com"))
    print(f"  success={r.success}  records={r.result.get('records', [])}")

    print("=== health_check ===")
    r = await health_check(HealthCheckInput(url="https://httpbin.org/status/200"))
    print(f"  success={r.success}  healthy={r.result.get('healthy')}")

    print("=== web_fetch ===")
    r = await web_fetch(WebFetchInput(url="https://httpbin.org/get", max_length=1000))
    print(f"  success={r.success}  length={r.result.get('length')}")

    print("=== github_list_repos ===")
    r = await github_list_repos(GitHubListReposInput(owner="octocat", per_page=3))
    print(f"  success={r.success}  count={r.result.get('count')}")

    print("=== kubectl_get (fallback test) ===")
    r = await kubectl_get(KubectlGetInput(resource="pods"))
    print(f"  success={r.success}  error={r.error}")

    print("\nALL TOOLS EXECUTED")


asyncio.run(main())
