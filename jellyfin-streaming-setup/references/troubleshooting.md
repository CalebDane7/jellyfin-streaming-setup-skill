# Jellyfin Troubleshooting Reference

## TV Cannot Find The Server

Work inward from the TV to the server:

1. Confirm the TV and server are on the same LAN/subnet.
2. Open the server URL manually in a browser on another device, for example `http://192.168.1.50:8096`.
3. Run `jellyfin_probe.py` from the server.
4. Check whether Jellyfin listens on the expected port.
5. Check host firewall rules for the configured HTTP port and `7359/udp`.
6. If the server is in Docker, confirm port publishing on the host, not only inside the container.
7. If local discovery fails but the manual URL works, proceed with the manual URL instead of spending time on discovery.

## TV Asks For A Password

If typing the password on the TV is slow or error-prone:

1. Look for Quick Connect on the TV login screen. Some clients put it behind Manual Login.
2. Keep the TV's code visible.
3. Authorize the code from an already-authenticated Jellyfin browser session, phone app, or:

```bash
python3 jellyfin-streaming-setup/scripts/quick_connect_authorize.py \
  --server-url http://SERVER_IP:8096 \
  --username YOUR_JELLYFIN_USER \
  --code "123 456"
```

4. If authorization fails, get a fresh TV code and retry once.
5. If Quick Connect is not visible, use the manual server URL and type the username/password carefully, or create a limited TV user in the Jellyfin dashboard.

Do not store the user's password or the TV code.

## Server Moved To Another Computer

The media files and server profile are separate concerns.

1. Find the existing Jellyfin config/data directory on the old drive or backup.
2. Back it up before starting Jellyfin on the new computer.
3. Start Jellyfin with the existing data directory if migration is intended.
4. If the media folder path changed, update library paths in the dashboard rather than creating a blank server.
5. Re-prove LAN URL and TV sign-in because the host IP probably changed.

## Port 8096 Does Not Work

Do not assume `8096` is active.

1. Check Jellyfin's network config or dashboard for the configured HTTP port.
2. Check active listeners:

```bash
python3 jellyfin-streaming-setup/scripts/jellyfin_probe.py --port 8096
```

3. On Windows, use the PowerShell probe to inspect listeners and firewall state.
4. On Linux, use `ss -ltnup`.
5. Use the actual configured port in the TV app.

## Playback Stutters Or Audio/Subtitles Drift

Find the playback mode first:

- Direct Play: file is delivered unchanged and server load should be low.
- Remux: container changes, audio and video streams stay untouched.
- Direct Stream: audio transcodes while video stays untouched.
- Transcode: video transcodes and server load can be high.

If the file is transcoding unexpectedly:

1. Check the TV/client codec support and subtitle format.
2. Try a more compatible test file such as H.264 video plus AAC audio in MP4 or MKV.
3. If the server has a supported GPU, configure hardware acceleration using Jellyfin docs.
4. Avoid burning subtitles when possible; subtitle burn-in can force expensive video transcoding.

If subtitles are early or late, repair subtitle timing separately from Jellyfin setup. Do not change server network settings for a subtitle timing issue.
