"""Audio asset helpers for the declarative video DSL."""

from __future__ import annotations

import contextlib
import hashlib
import json
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIO_CACHE = REPO_ROOT / "public" / "anim" / "audio" / "cache"
EXPORT_SCRIPT = REPO_ROOT / "scripts" / "export_strudel_audio.mjs"


@dataclass(frozen=True)
class PatternAudioRequest:
    """Description of a pattern audio render request."""

    pattern: str
    cps: float = 0.9
    cycles: int = 4
    tail: float = 0.5
    sample_pack: Optional[str] = None
    sample_rate: int = 48000
    channels: int = 2
    mode: str = "mini"

    def slug(self) -> str:
        payload = json.dumps(
            {
                "pattern": self.pattern,
                "cps": self.cps,
                "cycles": self.cycles,
                "tail": self.tail,
                "sample_pack": self.sample_pack or "",
                "sample_rate": self.sample_rate,
                "channels": self.channels,
                "mode": self.mode,
            },
            sort_keys=True,
        )
        digest = hashlib.sha1(payload.encode("utf-8")).hexdigest()
        return digest[:16]

    def filename(self) -> str:
        return f"pattern_{self.slug()}.wav"


def audio_path_for_request(request: PatternAudioRequest) -> Path:
    AUDIO_CACHE.mkdir(parents=True, exist_ok=True)
    return AUDIO_CACHE / request.filename()


def is_valid_audio_file(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size < 128:
        return False
    try:
        with contextlib.closing(wave.open(str(path), "rb")) as wf:
            wf.getnframes()
            wf.getframerate()
        return True
    except (wave.Error, EOFError, OSError):
        return False


def ensure_audio_asset(request: PatternAudioRequest, *, force: bool = False, quiet: bool = False) -> Path:
    """Render the requested audio asset if needed and return its path."""

    path = audio_path_for_request(request)
    if not force and is_valid_audio_file(path):
        if not quiet:
            print(f"✓ Using cached audio for pattern '{request.pattern}' -> {path.name}")
        return path

    if not EXPORT_SCRIPT.exists():
        raise FileNotFoundError(f"Audio export script not found at {EXPORT_SCRIPT}")

    cmd = [
        "node",
        str(EXPORT_SCRIPT),
        "--pattern",
        request.pattern,
        "--cps",
        str(request.cps),
        "--cycles",
        str(request.cycles),
        "--tail",
        str(request.tail),
        "--out",
        str(path),
        "--sampleRate",
        str(request.sample_rate),
        "--channels",
        str(request.channels),
        "--mode",
        request.mode,
    ]
    if request.sample_pack:
        cmd.extend(["--samplePack", request.sample_pack])

    if not quiet:
        print(f"🎧 Rendering audio for pattern '{request.pattern}' → {path.name}")
    subprocess.run(cmd, check=True, cwd=REPO_ROOT)

    if not is_valid_audio_file(path):
        raise RuntimeError(
            f"Failed to render audio for pattern '{request.pattern}'. "
            f"Expected valid WAV at {path}"
        )
    return path


def require_cached_audio(request: PatternAudioRequest) -> Path:
    """Return the cached audio path, raising if it is missing or invalid."""

    path = audio_path_for_request(request)
    if not is_valid_audio_file(path):
        raise FileNotFoundError(
            f"Audio stem missing for pattern '{request.pattern}' (expected {path.name}). "
            "Run video_dsl.cli with --preload-audio to generate it."
        )
    return path


def dedupe_requests(requests: Iterable[PatternAudioRequest]) -> List[PatternAudioRequest]:
    seen: dict[str, PatternAudioRequest] = {}
    for request in requests:
        seen.setdefault(request.slug(), request)
    return list(seen.values())
