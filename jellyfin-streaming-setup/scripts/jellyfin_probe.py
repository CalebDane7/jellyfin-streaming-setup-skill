#!/usr/bin/env python3
"""Probe Jellyfin localhost and LAN URLs without storing credentials."""

from __future__ import annotations

import argparse
import ipaddress
import json
import socket
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Iterable


@dataclass
class ProbeResult:
    url: str
    ok: bool
    status: int | None
    server_name: str | None
    version: str | None
    error: str | None


def normalize_base_url(value: str) -> str:
    value = value.strip().rstrip("/")
    if not value:
        raise ValueError("server URL cannot be empty")
    if "://" not in value:
        value = "http://" + value
    return value


def local_addresses() -> list[str]:
    addresses: set[str] = {"127.0.0.1", "localhost"}

    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, family=socket.AF_INET):
            addresses.add(info[4][0])
    except OSError:
        pass

    # The UDP connect usually does not send traffic; it asks the OS which local
    # address would be used for a normal outbound route.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(1)
            sock.connect(("8.8.8.8", 80))
            addresses.add(sock.getsockname()[0])
    except OSError:
        pass

    clean: list[str] = []
    for address in sorted(addresses):
        try:
            ip = ipaddress.ip_address(address)
            if ip.is_unspecified or ip.is_multicast:
                continue
        except ValueError:
            pass
        clean.append(address)
    return clean


def candidate_urls(port: int) -> list[str]:
    return [f"http://{address}:{port}" for address in local_addresses()]


def probe(base_url: str, timeout: float) -> ProbeResult:
    base_url = normalize_base_url(base_url)
    url = base_url + "/System/Info/Public"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "jellyfin-streaming-setup-skill/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read().decode("utf-8", errors="replace")
            data = json.loads(payload) if payload.strip() else {}
            return ProbeResult(
                url=base_url,
                ok=200 <= response.status < 300,
                status=response.status,
                server_name=data.get("ServerName") or data.get("LocalAddress"),
                version=data.get("Version"),
                error=None,
            )
    except urllib.error.HTTPError as exc:
        return ProbeResult(
            url=base_url,
            ok=False,
            status=exc.code,
            server_name=None,
            version=None,
            error=f"HTTP {exc.code}",
        )
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return ProbeResult(
            url=base_url,
            ok=False,
            status=None,
            server_name=None,
            version=None,
            error=str(exc),
        )


def unique(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        normalized = normalize_base_url(value)
        if normalized not in seen:
            seen.add(normalized)
            out.append(normalized)
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server-url", action="append", help="Known Jellyfin base URL, e.g. http://192.168.1.50:8096")
    parser.add_argument("--port", type=int, default=8096, help="HTTP port to probe when --server-url is omitted")
    parser.add_argument("--timeout", type=float, default=3.0, help="HTTP timeout in seconds")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args(argv)

    urls = unique(args.server_url or candidate_urls(args.port))
    results = [probe(url, args.timeout) for url in urls]

    if args.json:
        print(json.dumps([asdict(result) for result in results], indent=2, sort_keys=True))
    else:
        for result in results:
            if result.ok:
                details = []
                if result.server_name:
                    details.append(f"name={result.server_name}")
                if result.version:
                    details.append(f"version={result.version}")
                print(f"OK   {result.url} HTTP {result.status}" + (f" ({', '.join(details)})" if details else ""))
            else:
                print(f"FAIL {result.url} {result.error or 'not reachable'}")

    return 0 if any(result.ok for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
