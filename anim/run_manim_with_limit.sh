#!/usr/bin/env bash
# Wrapper to execute Manim with a predictable memory ceiling so large scenes
# do not OOM the entire machine. Adjust MANIM_MAX_MEM_MB to raise/lower limits.
# NOTE: Always render with --media-dir public/anim (repo path) so Docker images
# bake updated assets. Rendering to ../public/anim will NOT be picked up.

set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 [manim args...]" >&2
  exit 1
fi

MEM_MB="${MANIM_MAX_MEM_MB:-8192}"
BYTES=$((MEM_MB * 1024 * 1024))
KILOBYTES=$((MEM_MB * 1024))

if command -v prlimit >/dev/null 2>&1; then
  echo "[run_manim_with_limit] Using prlimit with ${MEM_MB}MB cap" >&2
  exec prlimit --as="$BYTES" --rss="$BYTES" --data="$BYTES" -- poetry run manim "$@"
elif command -v ulimit >/dev/null 2>&1; then
  echo "[run_manim_with_limit] Using ulimit -Sv ${KILOBYTES}" >&2
  ulimit -Sv "$KILOBYTES"
  exec poetry run manim "$@"
else
  echo "[run_manim_with_limit] No prlimit/ulimit detected; running without cap" >&2
  exec poetry run manim "$@"
fi
