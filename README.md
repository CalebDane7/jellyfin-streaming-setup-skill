# Jellyfin Streaming Setup Skill

[![Public repo](https://img.shields.io/badge/repo-public-brightgreen)](https://github.com/CalebDane7/jellyfin-streaming-setup-skill)
[![Skill](https://img.shields.io/badge/Codex%20%2F%20Claude-skill-blue)](jellyfin-streaming-setup/SKILL.md)

Set up Jellyfin so a TV, phone, tablet, or browser can stream movies from a computer or home server.

This repository contains an agent skill for Codex, Claude Code, and other skill-aware coding agents. The goal is practical: take a normal computer or server with movie files on it, install or repair Jellyfin, expose it safely on the local network, add the movie library, connect the TV app, and prove playback instead of stopping at "the server is running."

## The problem this fixes

People usually get stuck on the same Jellyfin setup points:

- The server works on the computer but the TV cannot find it.
- The app asks for a password and does not obviously show Quick Connect.
- The computer changed IP addresses after moving drives or machines.
- Windows Firewall, ufw, firewalld, Docker port mapping, or a router blocks the TV.
- The server moved from one computer to another and a blank Jellyfin profile was accidentally created.
- Port `8096` is assumed even though the server is configured for a different port.
- The TV app connects once, then breaks after a reboot or network change.
- Playback stutters because the server is transcoding when the file could direct play.
- An agent says setup is done after a process check, without proving the real TV path.

This skill gives the agent a repeatable setup and recovery workflow with proof gates for the actual user path.

## What the skill does

- Detects the operating system and current Jellyfin state.
- Finds the active server URL on localhost and the LAN.
- Starts from the existing Jellyfin data directory when one exists, so existing users/libraries are not wiped.
- Uses official Jellyfin install paths for Windows, Linux, and containers.
- Checks the important network ports: HTTP `8096/tcp` by default, HTTPS `8920/tcp` when enabled, and local client discovery `7359/udp`.
- Helps open the right host firewall path only when needed.
- Adds or verifies a Movies library for personal media.
- Connects TV apps with Quick Connect when possible, or with the manual LAN URL when needed.
- Includes a generic Quick Connect authorizer that prompts for the Jellyfin password at runtime and never prints or stores it.
- Proves the result through HTTP, LAN reachability, active client/session evidence, and playback mode.

## Install for Codex

Clone the repo:

```bash
git clone https://github.com/CalebDane7/jellyfin-streaming-setup-skill.git
cd jellyfin-streaming-setup-skill
```

Copy the skill folder into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R jellyfin-streaming-setup ~/.codex/skills/
```

Or symlink it if you want local edits to update immediately:

```bash
mkdir -p ~/.codex/skills
ln -sfn "$PWD/jellyfin-streaming-setup" ~/.codex/skills/jellyfin-streaming-setup
```

Then ask Codex:

```text
Use $jellyfin-streaming-setup to set up Jellyfin so my TV can stream movies from this computer. Automate the checks and stop only for admin approval, my Jellyfin password, or a TV Quick Connect code.
```

## Install for Claude Code

Clone the repo, then copy or symlink the skill folder into `~/.claude/skills`:

```bash
git clone https://github.com/CalebDane7/jellyfin-streaming-setup-skill.git
cd jellyfin-streaming-setup-skill
mkdir -p ~/.claude/skills
cp -R jellyfin-streaming-setup ~/.claude/skills/
```

Symlink option:

```bash
mkdir -p ~/.claude/skills
ln -sfn "$PWD/jellyfin-streaming-setup" ~/.claude/skills/jellyfin-streaming-setup
```

Then ask Claude Code:

```text
Use the jellyfin-streaming-setup skill to install or repair Jellyfin, add my movie folder, connect the TV app, and prove playback.
```

## Quick start without an agent

Probe a server:

```bash
python3 jellyfin-streaming-setup/scripts/jellyfin_probe.py --port 8096
```

Probe a known URL:

```bash
python3 jellyfin-streaming-setup/scripts/jellyfin_probe.py --server-url http://192.168.1.50:8096
```

Authorize a TV Quick Connect code from an already-created Jellyfin user:

```bash
python3 jellyfin-streaming-setup/scripts/quick_connect_authorize.py \
  --server-url http://192.168.1.50:8096 \
  --username YOUR_JELLYFIN_USER \
  --code "123 456"
```

The script prompts for the password. It does not print the password, access token, or full code.

On Debian, Ubuntu, and derivatives, the Linux helper can use Jellyfin's official install script after verifying its checksum:

```bash
bash jellyfin-streaming-setup/scripts/setup_jellyfin_linux.sh --install
```

Without `--install`, it only probes the local machine:

```bash
bash jellyfin-streaming-setup/scripts/setup_jellyfin_linux.sh
```

On Windows, use the PowerShell probe from an ordinary terminal:

```powershell
powershell -ExecutionPolicy Bypass -File .\jellyfin-streaming-setup\scripts\jellyfin_windows_probe.ps1 -Port 8096
```

Run PowerShell as Administrator only if you deliberately want the helper to add local firewall rules:

```powershell
powershell -ExecutionPolicy Bypass -File .\jellyfin-streaming-setup\scripts\jellyfin_windows_probe.ps1 -Port 8096 -OpenFirewall
```

## Repository layout

```text
jellyfin-streaming-setup-skill/
├── README.md
├── jellyfin-streaming-setup/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── references/
│   │   ├── public-setup.md
│   │   └── troubleshooting.md
│   └── scripts/
│       ├── jellyfin_probe.py
│       ├── jellyfin_windows_probe.ps1
│       ├── quick_connect_authorize.py
│       └── setup_jellyfin_linux.sh
└── PROJECT_PLAN.md
```

## Safety boundaries

This skill is for personal media you have the right to store and stream.

It does not ask an agent to store Jellyfin passwords, tokens, cookies, one-time Quick Connect codes, or private LAN details in a repository. It also does not recommend exposing Jellyfin directly to the Internet. For remote access, use a VPN such as Tailscale or a correctly configured reverse proxy instead of opening Jellyfin straight to the public Internet.

## Sources

The workflow tracks Jellyfin's official docs for quick start, installation, networking, media libraries, Quick Connect, transcoding, and codec support:

- https://jellyfin.org/docs/general/quick-start/
- https://jellyfin.org/docs/general/installation/windows/
- https://jellyfin.org/docs/general/installation/linux/
- https://jellyfin.org/docs/general/installation/container/
- https://jellyfin.org/docs/general/post-install/networking/
- https://jellyfin.org/docs/general/server/quick-connect/
- https://jellyfin.org/docs/general/server/media/movies/
- https://jellyfin.org/docs/general/post-install/transcoding/
- https://jellyfin.org/docs/general/clients/codec-support/

## License

MIT.
