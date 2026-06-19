#!/usr/bin/env bash
# Batch re-render every declarative animation spec via video_dsl.
# Usage:
#   scripts/render_all_videos.sh [options] [-- <extra video_dsl args>]
#
# Options:
#   -q, --quality <l|m|h>   Quality preset passed to video_dsl CLI (default: l)
#   -m, --media-dir <path>  Output directory for rendered media (default: public/anim)
#   -i, --include <glob>    Additional glob (relative to anim/specs) to include. Repeatable.
#       --dry-run           Print commands without executing them.
#       --keep-cache        Do not force --disable-caching (enabled by default).
#       --preload-audio <auto|force|skip>
#                           Pass through to video_dsl CLI (default: auto).
#       --skip-srt          Do not run the post-render SRT ensure step.
#
# Examples:
#   scripts/render_all_videos.sh -q m
#   scripts/render_all_videos.sh --include 'lesson02*.py' --dry-run

set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." >/dev/null 2>&1 && pwd)
ANIM_DIR="$ROOT_DIR/anim"
SPECS_DIR="$ANIM_DIR/specs"
PYTHON_BIN=${PYTHON_BIN:-"$ROOT_DIR/.venv/bin/python"}
QUALITY="l"
MEDIA_DIR="$ROOT_DIR/public/anim"
DRY_RUN=0
DISABLE_CACHING=1
SKIP_SRT=0
INCLUDE_PATTERNS=()
EXTRA_ARGS=()

usage() {
    sed -n '1,20p' "$0"
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -q|--quality)
            QUALITY="$2"
            shift 2
            ;;
        -m|--media-dir)
            MEDIA_DIR="$2"
            shift 2
            ;;
        -i|--include)
            INCLUDE_PATTERNS+=("$2")
            shift 2
            ;;
        --dry-run)
            DRY_RUN=1
            shift
            ;;
        --skip-srt)
            SKIP_SRT=1
            shift
            ;;
        --keep-cache)
            DISABLE_CACHING=0
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        --)
            shift
            EXTRA_ARGS+=("$@")
            break
            ;;
        *)
            EXTRA_ARGS+=("$1")
            shift
            ;;
    esac
done

if [[ ${#INCLUDE_PATTERNS[@]} -eq 0 ]]; then
    INCLUDE_PATTERNS=("lesson*.py")
fi

if [[ ! -d "$SPECS_DIR" ]]; then
    echo "Specs directory not found: $SPECS_DIR" >&2
    exit 1
fi

if [[ ! -x "$PYTHON_BIN" ]]; then
    echo "Python interpreter not found or not executable: $PYTHON_BIN" >&2
    exit 1
fi

shopt -s nullglob
SPEC_FILES=()
for pattern in "${INCLUDE_PATTERNS[@]}"; do
    for spec in "$SPECS_DIR"/$pattern; do
        [[ -f "$spec" ]] || continue
        SPEC_FILES+=("$spec")
    done
done
shopt -u nullglob

if [[ ${#SPEC_FILES[@]} -eq 0 ]]; then
    echo "No spec files matched the provided patterns." >&2
    exit 1
fi

IFS=$'\n' read -r -d '' -a SPEC_FILES_SORTED < <(printf '%s\n' "${SPEC_FILES[@]}" | sort && printf '\0')

cd "$ANIM_DIR"

for spec_path in "${SPEC_FILES_SORTED[@]}"; do
    spec_rel=${spec_path#"$ANIM_DIR/"}
    if [[ "$spec_rel" == "__pycache__"* ]]; then
        continue
    fi
    if [[ "$spec_rel" == *.spec.md ]]; then
        continue
    fi
    printf '==> Rendering %s (quality=%s)\n' "$spec_rel" "$QUALITY"
    cmd=("$PYTHON_BIN" -m video_dsl.cli "$spec_rel" --render --media-dir "$MEDIA_DIR" --use-wrapper -q "$QUALITY")
    if [[ $DISABLE_CACHING -eq 1 ]]; then
        cmd+=("--disable-caching")
    fi
    cmd+=("${EXTRA_ARGS[@]}")
    if [[ $DRY_RUN -eq 1 ]]; then
        printf '    %q' "${cmd[@]}"
        printf '\n'
    else
        "${cmd[@]}"
    fi
    printf '\n'
done

if [[ $SKIP_SRT -eq 0 ]]; then
    printf '==> Ensuring SRT sidecars (quality=%s)\n' "$QUALITY"
    srt_cmd=("$PYTHON_BIN" "$ROOT_DIR/scripts/generate_srts_from_specs.py" -q "$QUALITY" --media-dir "$MEDIA_DIR")
    for pattern in "${INCLUDE_PATTERNS[@]}"; do
        srt_cmd+=("--include" "$pattern")
    done
    if [[ $DRY_RUN -eq 1 ]]; then
        srt_cmd+=("--dry-run")
        printf '    %q' "${srt_cmd[@]}"
        printf '\n'
    else
        "${srt_cmd[@]}"
    fi
fi
