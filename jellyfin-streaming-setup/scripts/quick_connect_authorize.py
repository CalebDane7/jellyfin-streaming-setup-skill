#!/usr/bin/env python3
"""Authorize a Jellyfin TV Quick Connect code without printing credentials."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import platform
import sys
import urllib.error
import urllib.parse
import urllib.request


CLIENT = "jellyfin-streaming-setup-skill"
VERSION = "1.0"


def normalize_base_url(value: str) -> str:
    value = value.strip().rstrip("/")
    if not value:
        raise ValueError("server URL cannot be empty")
    if "://" not in value:
        value = "http://" + value
    return value


def mask_code(code: str) -> str:
    return "".join("x" if char.isdigit() or char.isalpha() else char for char in code)


def request_json(url: str, *, method: str = "GET", headers: dict[str, str] | None = None, body: dict | None = None, timeout: float = 10.0) -> dict:
    data = None
    request_headers = {
        "Accept": "application/json",
        "User-Agent": f"{CLIENT}/{VERSION}",
    }
    if headers:
        request_headers.update(headers)
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        request_headers["Content-Type"] = "application/json"

    request = urllib.request.Request(url, data=data, headers=request_headers, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read().decode("utf-8", errors="replace")
        if not payload.strip():
            return {}
        return json.loads(payload)


def request_empty(url: str, *, method: str, headers: dict[str, str], timeout: float = 10.0) -> int:
    request = urllib.request.Request(
        url,
        data=b"",
        headers={
            "Accept": "application/json",
            "User-Agent": f"{CLIENT}/{VERSION}",
            **headers,
        },
        method=method,
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        response.read()
        return response.status


def auth_header(token: str | None = None) -> str:
    device = platform.node() or "local-machine"
    parts = [
        f'Client="{CLIENT}"',
        f'Device="{device}"',
        'DeviceId="jellyfin-streaming-setup-skill"',
        f'Version="{VERSION}"',
    ]
    if token:
        parts.append(f'Token="{token}"')
    return "MediaBrowser " + ", ".join(parts)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server-url", required=True, help="Jellyfin base URL, e.g. http://192.168.1.50:8096")
    parser.add_argument("--username", required=True, help="Jellyfin username that will authorize the TV")
    parser.add_argument("--code", required=True, help="Current Quick Connect code shown on the TV")
    parser.add_argument("--password-env", default="JELLYFIN_PASSWORD", help="Optional environment variable containing the Jellyfin password")
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args(argv)

    base_url = normalize_base_url(args.server_url)
    password = os.environ.get(args.password_env)
    if password is None:
        password = getpass.getpass(f"Password for Jellyfin user {args.username}: ")

    if not password:
        print("ERROR password is required", file=sys.stderr)
        return 2

    try:
        auth = request_json(
            base_url + "/Users/AuthenticateByName",
            method="POST",
            headers={"X-Emby-Authorization": auth_header()},
            body={"Username": args.username, "Pw": password},
            timeout=args.timeout,
        )
    except urllib.error.HTTPError as exc:
        print(f"AUTH_FAILED status={exc.code}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"AUTH_FAILED error={exc}", file=sys.stderr)
        return 1
    finally:
        password = ""

    token = str(auth.get("AccessToken") or "")
    user = auth.get("User") or {}
    user_id = str(user.get("Id") or "")
    user_name = str(user.get("Name") or args.username)
    if not token or not user_id:
        print("AUTH_FAILED missing token or user id", file=sys.stderr)
        return 1

    headers = {
        "X-Emby-Token": token,
        "X-Emby-Authorization": auth_header(token),
    }
    raw_code = args.code.strip()
    candidates = []
    for code in (raw_code.replace(" ", ""), raw_code):
        if code and code not in candidates:
            candidates.append(code)

    for code in candidates:
        endpoint = (
            base_url
            + "/QuickConnect/Authorize?code="
            + urllib.parse.quote(code, safe="")
            + "&userId="
            + urllib.parse.quote(user_id, safe="")
        )
        try:
            status = request_empty(endpoint, method="POST", headers=headers, timeout=args.timeout)
            print(f"QUICK_CONNECT_AUTHORIZED user={user_name} status={status} code_format={mask_code(code)}")
            return 0
        except urllib.error.HTTPError as exc:
            print(f"QUICK_CONNECT_ATTEMPT_FAILED status={exc.code} code_format={mask_code(code)}", file=sys.stderr)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"QUICK_CONNECT_ATTEMPT_FAILED error={exc} code_format={mask_code(code)}", file=sys.stderr)

    print("QUICK_CONNECT_FAILED get a fresh TV code and retry", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
