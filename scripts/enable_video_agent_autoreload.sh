#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF' >&2
Usage: enable_video_agent_autoreload.sh [--enable|--disable]
  --enable   Set VIDEO_AGENT_AUTORELOAD=1 (default)
  --disable  Set VIDEO_AGENT_AUTORELOAD=0
EOF
}

MODE="enable"
if [[ $# -gt 0 ]]; then
  case "$1" in
    --enable) MODE="enable" ;;
    --disable) MODE="disable" ;;
    -h|--help) usage; exit 0 ;;
    *) usage; exit 1 ;;
  esac
fi

SERVICE_FILE="/etc/systemd/system/music-course-video-agent.service"
SERVICE_NAME="music-course-video-agent"
ENV_PATTERN="Environment=VIDEO_AGENT_AUTORELOAD="
TARGET_VALUE=$([[ "${MODE}" == "enable" ]] && echo "1" || echo "0")
ENV_LINE="${ENV_PATTERN}${TARGET_VALUE}"
MODE_WORD=$([[ "${MODE}" == "enable" ]] && echo "enabled" || echo "disabled")

if [[ "${EUID}" -ne 0 ]]; then
  echo "This script must be run as root (try: sudo $0)" >&2
  exit 1
fi

if [[ ! -f "${SERVICE_FILE}" ]]; then
  echo "Service file not found: ${SERVICE_FILE}" >&2
  exit 1
fi

tmp_file="$(mktemp)"
cleanup() { rm -f "${tmp_file}"; }
trap cleanup EXIT

if grep -qF "${ENV_LINE}" "${SERVICE_FILE}"; then
  echo "Auto-reload already ${MODE_WORD} in ${SERVICE_FILE}"
else
  awk -v line="${ENV_LINE}" -v pattern="${ENV_PATTERN}" '
    BEGIN { inserted = 0 }
    {
      if ($0 ~ pattern) next
      print
      if ($0 ~ /^\[Service\]/ && !inserted) {
        print line
        inserted = 1
      }
    }
    END {
      if (!inserted) {
        exit 42
      }
    }
  ' "${SERVICE_FILE}" > "${tmp_file}" || {
    status=$?
    if [[ $status -eq 42 ]]; then
      echo "Could not find [Service] section in ${SERVICE_FILE}" >&2
    fi
    exit "${status}"
  }
  cp "${tmp_file}" "${SERVICE_FILE}"
  echo "Set ${ENV_LINE} in ${SERVICE_FILE}"
fi

systemctl daemon-reload
systemctl enable "${SERVICE_NAME}"
systemctl restart "${SERVICE_NAME}"
systemctl status "${SERVICE_NAME}" --no-pager

echo "Auto-reload ${MODE_WORD} and service restarted. Tail logs with:"
echo "  journalctl -u ${SERVICE_NAME} -f"
