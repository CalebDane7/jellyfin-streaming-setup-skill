#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8096}"
INSTALL=0
OPEN_FIREWALL=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --install)
      INSTALL=1
      shift
      ;;
    --open-firewall)
      OPEN_FIREWALL=1
      shift
      ;;
    --port)
      PORT="${2:?--port requires a value}"
      shift 2
      ;;
    -h|--help)
      cat <<'EOF'
Usage: setup_jellyfin_linux.sh [--install] [--open-firewall] [--port 8096]

Without --install, this script only probes local Jellyfin state.
With --install, it uses Jellyfin's official Debian/Ubuntu installer after
downloading and verifying the published sha256sum file.
EOF
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

echo "== System =="
uname -a || true
command -v systemctl >/dev/null 2>&1 && systemctl is-active jellyfin || true

if [[ "$INSTALL" -eq 1 ]]; then
  if ! command -v curl >/dev/null 2>&1; then
    echo "curl is required for the official Jellyfin install script." >&2
    exit 1
  fi
  if ! command -v sha256sum >/dev/null 2>&1; then
    echo "sha256sum is required to verify the official Jellyfin install script." >&2
    exit 1
  fi

  workdir="$(mktemp -d)"
  trap 'rm -rf "$workdir"' EXIT
  cd "$workdir"
  echo "Downloading official Jellyfin Debian/Ubuntu installer and checksum..."
  curl -fsS https://repo.jellyfin.org/install-debuntu.sh -O
  curl -fsS https://repo.jellyfin.org/install-debuntu.sh.sha256sum -O
  sha256sum -c install-debuntu.sh.sha256sum
  echo "Checksum verified. Running installer with sudo..."
  sudo bash install-debuntu.sh
fi

echo "== Service =="
if command -v systemctl >/dev/null 2>&1; then
  systemctl status jellyfin --no-pager || true
fi

echo "== Listeners =="
if command -v ss >/dev/null 2>&1; then
  ss -ltnup | grep -E "(:${PORT}\b|:8096\b|:8920\b|:7359\b|jellyfin)" || true
elif command -v netstat >/dev/null 2>&1; then
  netstat -ltnup | grep -E "(:${PORT}\b|:8096\b|:8920\b|:7359\b|jellyfin)" || true
fi

if [[ "$OPEN_FIREWALL" -eq 1 ]]; then
  echo "== Firewall =="
  if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -qi active; then
    sudo ufw allow "${PORT}/tcp"
    sudo ufw allow 7359/udp
  elif command -v firewall-cmd >/dev/null 2>&1 && sudo firewall-cmd --state >/dev/null 2>&1; then
    sudo firewall-cmd --add-port="${PORT}/tcp" --permanent
    sudo firewall-cmd --add-port=7359/udp --permanent
    sudo firewall-cmd --reload
  else
    echo "No active ufw/firewalld firewall detected by this helper."
  fi
fi

echo "== HTTP Probe =="
if command -v python3 >/dev/null 2>&1; then
  script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  python3 "$script_dir/jellyfin_probe.py" --port "$PORT" || true
elif command -v curl >/dev/null 2>&1; then
  curl -fsS "http://127.0.0.1:${PORT}/System/Info/Public" || true
fi
