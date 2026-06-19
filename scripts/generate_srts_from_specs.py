#!/usr/bin/env python3
"""Generate/ensure .srt sidecars for declarative video specs.

This tool reads anim/specs/*.py, extracts `video.scenes[*].voiceover` plus
scene durations, and writes a best-effort SRT timeline alongside rendered MP4s:

  public/anim/videos/<spec_stem>/<quality_dir>/<SceneClass>.srt

We only emit subtitles for scenes with non-empty `voiceover`.
Timing is approximate (sentence/phrase splitting + proportional word weights),
but good enough to keep the site from lacking captions when voiceover exists.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _quality_dir(quality: str) -> str:
    quality = quality.lower()
    if quality == "l":
        return "480p15"
    if quality == "m":
        return "720p30"
    if quality == "h":
        return "1080p60"
    raise ValueError(f"Unsupported quality: {quality}")


def _format_srt_timestamp(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    ms_total = int(round(seconds * 1000.0))
    ms = ms_total % 1000
    s_total = ms_total // 1000
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _wrap_srt_text(text: str, width: int = 42) -> str:
    words = text.split()
    if not words:
        return ""
    lines: list[str] = []
    current: list[str] = []
    length = 0
    for w in words:
        new_len = len(w) if not current else length + 1 + len(w)
        if current and new_len > width:
            lines.append(" ".join(current))
            current = [w]
            length = len(w)
        else:
            current.append(w)
            length = new_len
    if current:
        lines.append(" ".join(current))
    return "\n".join(lines)


_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _split_voiceover(text: str) -> list[str]:
    text = " ".join(text.strip().split())
    if not text:
        return []
    parts = [p.strip() for p in _SENTENCE_SPLIT_RE.split(text) if p.strip()]
    # If we still have giant blocks, split by commas as a fallback.
    out: list[str] = []
    for part in parts:
        if len(part) <= 140:
            out.append(part)
            continue
        comma_parts = [p.strip() for p in re.split(r",\s+", part) if p.strip()]
        out.extend(comma_parts if comma_parts else [part])
    return out


def _count_words(text: str) -> int:
    return len([w for w in text.split() if w])


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    text: str


def _build_cues(video) -> list[Cue]:
    cues: list[Cue] = []
    t = 0.0
    for scene in getattr(video, "scenes", []) or []:
        duration = float(getattr(scene, "duration", 0.0) or 0.0)
        voiceover = str(getattr(scene, "voiceover", "") or "").strip()
        if duration <= 0:
            t += max(duration, 0.0)
            continue
        if not voiceover:
            t += duration
            continue

        chunks = _split_voiceover(voiceover)
        if not chunks:
            t += duration
            continue

        weights = [_count_words(chunk) for chunk in chunks]
        total_weight = sum(weights) or len(chunks)
        # Ensure a tiny minimum per-cue duration while keeping total == scene duration.
        min_cue = 1.0
        raw = [max(min_cue, duration * (w / total_weight)) for w in weights]
        raw_sum = sum(raw) or duration
        scaled = [d * (duration / raw_sum) for d in raw]

        cue_start = t
        for chunk, seg_dur in zip(chunks, scaled):
            cue_end = min(t + duration, cue_start + max(0.2, seg_dur))
            cues.append(Cue(start=cue_start, end=cue_end, text=chunk))
            cue_start = cue_end

        t += duration
    return cues


def _write_srt(path: Path, cues: Sequence[Cue]) -> None:
    lines: list[str] = []
    idx = 1
    for cue in cues:
        if cue.end <= cue.start:
            continue
        text = _wrap_srt_text(cue.text)
        if not text:
            continue
        lines.extend(
            [
                str(idx),
                f"{_format_srt_timestamp(cue.start)} --> {_format_srt_timestamp(cue.end)}",
                text,
                "",
            ]
        )
        idx += 1
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def _load_spec_module(spec_path: Path):
    module_name = f"video_spec_{spec_path.stem}_{abs(hash(spec_path))}"
    spec = importlib.util.spec_from_file_location(module_name, spec_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load spec: {spec_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def _select_scene_class_name(module) -> str | None:
    # Mirror video_dsl.cli: "first DeclarativeScene subclass found"
    try:
        from anim.video_dsl.runtime import DeclarativeScene  # type: ignore
    except Exception:  # pragma: no cover
        from video_dsl.runtime import DeclarativeScene  # type: ignore

    for _, cls in module.__dict__.items():
        if isinstance(cls, type) and issubclass(cls, DeclarativeScene) and cls is not DeclarativeScene:
            return cls.__name__
    return None


def _iter_spec_files(specs_dir: Path, patterns: Iterable[str]) -> list[Path]:
    out: list[Path] = []
    for pattern in patterns:
        out.extend(sorted(specs_dir.glob(pattern)))
    # de-dupe while preserving order
    unique: list[Path] = []
    seen: set[Path] = set()
    for p in out:
        if p in seen:
            continue
        seen.add(p)
        if p.is_file() and p.suffix == ".py" and p.name != "__init__.py":
            unique.append(p)
    return unique


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate SRT sidecars from anim/specs voiceover.")
    parser.add_argument(
        "-q",
        "--quality",
        choices=["l", "m", "h"],
        default="l",
        help="Quality dir to target (l=480p15, m=720p30, h=1080p60).",
    )
    parser.add_argument(
        "-m",
        "--media-dir",
        default=str(PROJECT_ROOT / "public/anim"),
        help="Media dir (default: public/anim).",
    )
    parser.add_argument(
        "-i",
        "--include",
        action="append",
        default=[],
        help="Glob (relative to anim/specs) to include. Repeatable.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print what would be written.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing SRT files.")
    args = parser.parse_args(argv)

    specs_dir = PROJECT_ROOT / "anim" / "specs"
    patterns = args.include or ["lesson*.py"]
    spec_files = _iter_spec_files(specs_dir, patterns)
    media_dir = Path(args.media_dir).resolve()
    out_quality_dir = _quality_dir(args.quality)

    # Ensure specs can import `anim.*` and repo-root modules consistently.
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))

    wrote = 0
    skipped = 0
    for spec_path in spec_files:
        try:
            module = _load_spec_module(spec_path)
        except Exception:
            continue

        video = getattr(module, "video", None)
        if video is None:
            continue

        cues = _build_cues(video)
        if not cues:
            continue  # no voiceover content => no subtitles

        scene_name = _select_scene_class_name(module)
        output_dir = media_dir / "videos" / spec_path.stem / out_quality_dir
        if not output_dir.exists():
            continue

        candidates: list[Path] = []
        if scene_name:
            primary = output_dir / f"{scene_name}.mp4"
            if primary.exists():
                candidates.append(primary)

        # Also write subtitles for the "legacy-copied" mp4, if present.
        mp4s = [p for p in sorted(output_dir.glob("*.mp4")) if p.is_file()]
        if scene_name:
            for mp4 in mp4s:
                if mp4.stem != scene_name:
                    candidates.append(mp4)
                    break
        elif mp4s:
            candidates.append(mp4s[0])

        for mp4 in candidates:
            srt_path = mp4.with_suffix(".srt")
            if srt_path.exists() and not args.force:
                skipped += 1
                continue
            if args.dry_run:
                print(f"Would write: {srt_path.relative_to(PROJECT_ROOT)}")
                wrote += 1
                continue
            _write_srt(srt_path, cues)
            wrote += 1

    if args.dry_run:
        print(f"dry-run: would write {wrote}, skipped {skipped}")
    else:
        print(f"wrote {wrote}, skipped {skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

