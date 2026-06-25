# Public Jellyfin Setup Reference

Use this reference for public, portable Jellyfin setup. Keep user-specific values in the live session only.

## Official Baseline

Jellyfin's official quick start is:

1. Install and launch Jellyfin on the computer that will be the media server.
2. Complete the setup wizard, create an admin account, add media, and adjust settings.
3. Install client apps when needed.

Official networking behavior:

- HTTP defaults to `8096/tcp`.
- HTTPS defaults to `8920/tcp` when enabled.
- Local client discovery uses `7359/udp`.
- Jellyfin is self-hosted and does not need to be exposed to the Internet for local streaming.
- Direct Internet port forwarding is not recommended as the normal remote-access fix.

Quick Connect:

- A new TV/client displays a temporary code.
- An already-authenticated browser, phone, or helper script authorizes that code.
- Some clients may require opening Manual Login before the Quick Connect option appears.
- If a code expires or fails, get a fresh code from the TV.

Movies library:

- Use the `Movies` library type for movies.
- Common formats such as `mp4` and `mkv` are supported.
- A reliable layout is one folder per movie, named like `Movie Name (Year)`, with the video file inside.

## Windows Setup Notes

1. Install Jellyfin from the official Windows download.
2. Start Jellyfin from the tray app or installed executable.
3. Open `http://localhost:8096` or the configured port to finish the wizard.
4. Run the Windows probe:

```powershell
powershell -ExecutionPolicy Bypass -File .\jellyfin-streaming-setup\scripts\jellyfin_windows_probe.ps1 -Port 8096
```

5. If the TV cannot reach the server but localhost works, run PowerShell as Administrator and add local firewall rules:

```powershell
powershell -ExecutionPolicy Bypass -File .\jellyfin-streaming-setup\scripts\jellyfin_windows_probe.ps1 -Port 8096 -OpenFirewall
```

Use `-OpenFirewall` only after confirming the server should be reachable from the local network.

## Linux Setup Notes

Debian, Ubuntu, and derivatives can use Jellyfin's official install script after checksum verification:

```bash
bash jellyfin-streaming-setup/scripts/setup_jellyfin_linux.sh --install
```

Without `--install`, the helper only probes local state:

```bash
bash jellyfin-streaming-setup/scripts/setup_jellyfin_linux.sh
```

Common Linux checks:

```bash
systemctl status jellyfin --no-pager
ss -ltnup | rg '8096|8920|7359|jellyfin'
curl -fsS http://127.0.0.1:8096/System/Info/Public
```

If `ufw` is active:

```bash
sudo ufw allow 8096/tcp
sudo ufw allow 7359/udp
```

If `firewalld` is active:

```bash
sudo firewall-cmd --add-port=8096/tcp --permanent
sudo firewall-cmd --add-port=7359/udp --permanent
sudo firewall-cmd --reload
```

Adjust `8096` if Jellyfin is configured for another HTTP port.

## Container Setup Notes

Use the official image `jellyfin/jellyfin` or `ghcr.io/jellyfin/jellyfin`.

For Linux hosts, publish at least:

- `8096:8096/tcp`
- `7359:7359/udp`

Keep config/cache/media paths persistent. Example shape:

```bash
docker run -d \
  --name jellyfin \
  -p 8096:8096/tcp \
  -p 7359:7359/udp \
  -v /srv/jellyfin/config:/config \
  -v /srv/jellyfin/cache:/cache \
  -v /srv/media:/media:ro \
  --restart unless-stopped \
  jellyfin/jellyfin:latest
```

The Jellyfin docs recommend native installs instead of Docker on Windows or macOS hosts.

## Proof Checklist

Before saying setup is complete:

- `GET /System/Info/Public` works on localhost.
- `GET /System/Info/Public` works on the LAN URL the client will use.
- The host firewall allows the configured HTTP port.
- The TV/client either discovers the server or manually connects to the LAN URL.
- Sign-in succeeds with Quick Connect or password.
- A movie appears in the client.
- Playback starts.
- If playback stutters, the dashboard/logs identify Direct Play, Remux, Direct Stream, or Transcode.
