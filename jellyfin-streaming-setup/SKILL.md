---
name: jellyfin-streaming-setup
description: Set up, connect, and troubleshoot Jellyfin for streaming movies from a computer or home server to TV apps, phones, tablets, and browsers. Use when Codex needs to install or start Jellyfin, preserve an existing server profile, open local network access, find the LAN URL, add movie libraries, connect Android TV/Roku/WebOS/other clients, authorize Quick Connect codes, diagnose password/login prompts, repair firewall or port issues, prove TV playback, or reduce transcoding/direct-play problems.
---

# Jellyfin Streaming Setup

## Purpose

Help a user stream personal movie files from a computer or server to a TV or other client with Jellyfin. Do the setup, diagnostics, and repair work directly when the machine is reachable; stop only for real blockers such as admin elevation, account password entry, a one-time TV Quick Connect code, or physical device access.

## Public Safety Rules

- Never store Jellyfin passwords, access tokens, cookies, recovery codes, Quick Connect codes, LAN IPs, device identifiers, or user-specific media paths in the skill, commits, logs, plans, or screenshots.
- Prompt for passwords and one-time TV codes only at runtime.
- Do not wipe or replace an existing Jellyfin data directory. If a server profile exists, preserve it and repair around it.
- Do not expose Jellyfin directly to the Internet as the default fix. Keep the first setup local-LAN only. For remote access, prefer a VPN or a properly configured reverse proxy.
- Use official Jellyfin docs for install, networking, Quick Connect, media layout, transcoding, and codec behavior.

## Fast Setup Workflow

1. Identify the target machine and media folder.
   - Confirm OS, current user, shell, package manager, and whether the request targets the current machine or a named server.
   - Ask for the movie folder only if it cannot be discovered safely.
   - Check for existing Jellyfin data before installing or starting a new profile.

2. Install or locate Jellyfin.
   - Windows: use Jellyfin's official Windows installer path. If installed, locate the executable and data directory before doing anything else.
   - Debian/Ubuntu derivatives: use Jellyfin's official install script only after verifying the checksum, or use the distro/repository method the user approves.
   - Other Linux distributions: prefer a supported package or an official Linux container.
   - Containers: publish `8096/tcp` for HTTP and `7359/udp` for local client discovery unless the user deliberately chooses different ports.

3. Start the server without losing the profile.
   - If a process exists but no port responds, inspect logs before killing it.
   - If a port is customized, carry that port forward instead of forcing `8096`.
   - Prove `GET /System/Info/Public` on localhost before moving to LAN checks.

4. Make the server reachable on the local network.
   - Default HTTP port is `8096/tcp`; HTTPS is `8920/tcp` when configured; local discovery uses `7359/udp`.
   - Use `scripts/jellyfin_probe.py` to find reachable localhost and LAN URLs.
   - Check host firewall before router settings. For first-time home streaming, the TV and server should be on the same LAN/subnet.
   - Do not recommend direct Internet port forwarding as the normal fix.

5. Add or verify the media library.
   - Use the Jellyfin setup wizard or dashboard to add a `Movies` library.
   - Prefer movie folders named like `Movie Name (Year)` with the video file inside.
   - Confirm the Jellyfin service account or container user can read the media folder.

6. Connect the TV or client.
   - First try local discovery.
   - If discovery fails, manually enter the proven LAN URL, for example `http://192.168.1.50:8096`.
   - If the TV shows a Quick Connect code, prefer Quick Connect over password typing.
   - Use `scripts/quick_connect_authorize.py` only with the current code from the TV and an already-created Jellyfin user. The script prompts for the password and does not print the token.

7. Prove the real path.
   - Server process alone is not proof.
   - Prove localhost HTTP, LAN HTTP, client connection/session evidence, and at least one playback attempt when the user needs streaming to the TV.
   - For playback quality issues, identify whether the session is Direct Play, Remux, Direct Stream, or Transcode before changing files or transcoding settings.

## Command Helpers

Probe a server or port:

```bash
python3 jellyfin-streaming-setup/scripts/jellyfin_probe.py --port 8096
python3 jellyfin-streaming-setup/scripts/jellyfin_probe.py --server-url http://192.168.1.50:8096
```

Authorize a TV Quick Connect code:

```bash
python3 jellyfin-streaming-setup/scripts/quick_connect_authorize.py \
  --server-url http://192.168.1.50:8096 \
  --username YOUR_JELLYFIN_USER \
  --code "123 456"
```

Linux probe or install helper:

```bash
bash jellyfin-streaming-setup/scripts/setup_jellyfin_linux.sh
bash jellyfin-streaming-setup/scripts/setup_jellyfin_linux.sh --install
```

Windows probe:

```powershell
powershell -ExecutionPolicy Bypass -File .\jellyfin-streaming-setup\scripts\jellyfin_windows_probe.ps1 -Port 8096
```

## Troubleshooting Priority

When the client cannot connect:

1. Prove the server is running and responding locally.
2. Prove the server is bound to the expected port.
3. Prove the LAN URL from another device or from the server's LAN interface.
4. Check host firewall rules for the configured HTTP port and `7359/udp`.
5. Check whether the TV and server are on the same subnet/VLAN.
6. Enter the LAN URL manually if discovery fails.
7. Use Quick Connect for sign-in if typing a password on the TV is the blocker.
8. Inspect Jellyfin logs and client session state before changing advanced settings.

Use `references/public-setup.md` and `references/troubleshooting.md` for detailed operating-system and proof notes.
