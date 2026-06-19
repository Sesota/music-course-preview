#!/usr/bin/env python3
"""Mix a cached gTTS voiceover file with a pattern audio stem via ffmpeg.

The script is intentionally lightweight so it can be called right after a
VoiceoverScene render without opening a DAW. Typical workflow:

1. Render the scene once so manim-voiceover caches the narration under
   ``media/voiceovers``.
2. Run this script, pointing it at the cached ``*.mp3`` file and the pattern
   stem from ``public/anim/audio``.
3. Pass the resulting mix file back to Manim (rename the output so it replaces
   the cached voiceover file or use ``VoiceoverHelpers.play_pattern_audio``).

Example::

    python scripts/mix_voiceover_with_pattern.py \
        --voiceover media/voiceovers/linear-intro.mp3 \
        --pattern public/anim/audio/lesson01_reference_pattern.wav \
        --output media/voiceovers/linear-intro-mixed.mp3 \
        --pattern-offset 0.8 --voiceover-gain 1.0 --pattern-gain 0.55

Requirements: ``ffmpeg`` must be available on the PATH.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Mix voiceover narration with pattern audio.")
    parser.add_argument("--voiceover", type=Path, required=True, help="Path to cached voiceover file (mp3/wav)")
    parser.add_argument("--pattern", type=Path, required=True, help="Path to pattern stem (wav/mp3)")
    parser.add_argument("--output", type=Path, required=True, help="Destination mixed file")
    parser.add_argument("--voiceover-gain", type=float, default=1.0, help="Gain multiplier applied to voiceover track")
    parser.add_argument("--pattern-gain", type=float, default=0.6, help="Gain multiplier applied to pattern track")
    parser.add_argument("--pattern-offset", type=float, default=0.0, help="Seconds to delay the pattern track before mixing")
    parser.add_argument("--master-gain", type=float, default=1.0, help="Gain multiplier applied after mixing")
    return parser.parse_args()


def ensure_ffmpeg() -> str:
    path = shutil.which("ffmpeg")
    if path is None:
        sys.exit("ffmpeg not found in PATH. Install it and try again.")
    return path


def build_filter(args: argparse.Namespace) -> str:
    delay_ms = max(0.0, args.pattern_offset) * 1000
    pattern_chain = f"[1:a]adelay={delay_ms}:{delay_ms},volume={args.pattern_gain}[pattern];"
    voice_chain = f"[0:a]volume={args.voiceover_gain}[voice];"
    mix_chain = f"[voice][pattern]amix=inputs=2:duration=longest,volume={args.master_gain}[mix]"
    return pattern_chain + voice_chain + mix_chain


def run_ffmpeg(ffmpeg: str, args: argparse.Namespace) -> None:
    filter_complex = build_filter(args)
    output_dir = args.output.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(args.voiceover),
        "-i",
        str(args.pattern),
        "-filter_complex",
        filter_complex,
        "-map",
        "[mix]",
        str(args.output),
    ]

    subprocess.run(cmd, check=True)
    print(f"Mixed audio written to {args.output}")


def main() -> None:
    args = parse_args()
    ffmpeg = ensure_ffmpeg()
    run_ffmpeg(ffmpeg, args)


if __name__ == "__main__":
    main()
