"""DNS Lookup tool — resolve hostnames via dnspython.

Works without any credentials. Pure network call.
"""

from __future__ import annotations

import time

from logging_config import get_logger
from schemas import DnsLookupInput, ToolResponse

log = get_logger("tools.dns_lookup")


async def dns_lookup(inp: DnsLookupInput) -> ToolResponse:
    """Resolve a hostname to DNS records."""
    start = time.perf_counter()

    try:
        import dns.resolver

        resolver = dns.resolver.Resolver()
        resolver.timeout = 5
        resolver.lifetime = 5

        answers = resolver.resolve(inp.hostname, inp.record_type)
        records = [str(rdata) for rdata in answers]

        duration = (time.perf_counter() - start) * 1000
        log.info("dns_lookup", hostname=inp.hostname, type=inp.record_type, count=len(records))
        return ToolResponse(
            tool="dns_lookup",
            success=True,
            result={
                "hostname": inp.hostname,
                "record_type": inp.record_type,
                "records": records,
                "count": len(records),
            },
            duration_ms=round(duration, 2),
        )
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("dns_lookup_error", hostname=inp.hostname, error=str(e))
        return ToolResponse(tool="dns_lookup", success=False, error=str(e), duration_ms=round(duration, 2))
