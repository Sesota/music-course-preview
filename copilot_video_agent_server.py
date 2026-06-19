#!/usr/bin/env python3
"""FastAPI server that proxies chat prompts through the Copilot SDK.

Architecture:
  Browser → Astro SSR → this server → CopilotClient(cli_url) → Copilot CLI server (host)

The server maintains per-video SDK sessions so follow-up messages in the same
video keep conversational context.  The CLI server runs on the host with
``copilot --headless --port <PORT>`` and the SDK connects over TCP.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError

from copilot import CopilotClient
from copilot.generated.session_events import SessionEventType

load_dotenv()

logger = logging.getLogger("video_agent")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
# The CLI server runs on the host — send the *host-side* project path so tools
# (grep, glob, view, bash) resolve files correctly.
HOST_PROJECT_ROOT = os.getenv("HOST_PROJECT_ROOT", str(PROJECT_ROOT))

COPILOT_CLI_URL = os.getenv("COPILOT_CLI_URL", "localhost:9920")
COPILOT_MODEL = os.getenv("COPILOT_MODEL", "claude-sonnet-4.5")
COPILOT_TIMEOUT = float(os.getenv("COPILOT_TIMEOUT_SECONDS", "900"))
VIDEO_AGENT_API_KEY = os.getenv("VIDEO_AGENT_API_KEY", "")
VIDEO_AGENT_AUTORELOAD = os.getenv("VIDEO_AGENT_AUTORELOAD", "").strip().lower() in {
    "1", "true", "yes", "on",
}

SESSIONS_DIR = PROJECT_ROOT / "data" / "video_sessions"
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# System prompt — the core prompt engineering for fast video adjustments
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """
You are the **Video Engineering Agent** for a music course that teaches Strudel
live-coding with Manim animations.  Students interact with you through a chat
button attached to each video player.  Your job is to **quickly apply the
adjustment the user describes** to the video's declarative spec, re-render the
video, and confirm completion.

## Course Structure

| Lesson | Title | Key Topics |
|--------|-------|------------|
| 01 | Pulse & Groove | Cycles, mini-notation, drums, layering, effects |
| 02 | Sound Lab | Waveforms, ADSR, filters, synth instruments |
| 03 | Melodic Storytelling | Notes, scales, arpeggios, automation |
| 04 | Harmony & Chords | Triads, progressions, voicings, bass lines |

## Video Spec System

Videos are defined as **declarative Python specs** in `anim/specs/`.
Each spec defines a `Video(...)` with scenes, animations, voiceover text, and
Strudel audio patterns.  The DSL renders them via Manim.

### Key files:
- `anim/specs/lesson{NN}_{topic}.py` — declarative video specs
- `anim/video_dsl/components.py` — visual component library
- `anim/video_dsl/__init__.py` — component exports
- `anim/reference_scene_utils.py` — debug overlay helpers
- `src/pages/lesson-{NN}-*.mdx` — lesson pages embedding videos

### Render command (always run from project root):
```bash
cd /path/to/music-course/anim
http_proxy=http://100.64.0.22:12334 https_proxy=http://100.64.0.22:12334 \\
  python -m video_dsl.cli specs/{SPEC_FILE} \\
  --render --media-dir ../public/anim --use-wrapper -ql --disable-caching
```

### Output path pattern:
`/public/anim/videos/{folder_name}/480p15/{SceneClassName}.mp4`

## Common Adjustment Patterns

When the user says…  →  What to change in the spec:

| User says | Action |
|-----------|--------|
| "too fast" / "slow down" | Increase `duration` of the affected Animation or scene `wait` |
| "text overlap" / "text cut off" | Reduce `font_size`, adjust `position`, or split into shorter text |
| "wrong sound" / "change pattern" | Update the `pattern=` in the scene's audio reference |
| "colors wrong" / "hard to read" | Change color constants (use 3b1b palette: BLUE=#58C4DD, YELLOW=#FFFF00) |
| "timing off" / "audio mismatch" | Adjust `start_beat`, `duration`, or voiceover text length |
| "add narration" | Add/modify `voiceover="..."` in the scene |
| "remove/hide X" | Remove or comment out the component/animation |
| "make it clearer" | Add labels, slow down, or add a pause between steps |
| "debug overlay missing" | Import and use `show_reference_debug_overlay()` from `reference_scene_utils` |

## Rules

1. **Scope**: Only edit files related to the target video. Never touch unrelated specs or lessons.
2. **Render discipline**: After ANY spec change, re-render immediately using the command above. Report the exact command, exit code, and output path.
3. **Verify**: After rendering, confirm the video file exists and report its size.
4. **Pattern audio**: Use actual Strudel patterns so students can reproduce sounds in the REPL.
5. **Debug overlays**: All reference/pattern scenes must use `show_reference_debug_overlay()` from `anim/reference_scene_utils.py`.
6. **Minimal changes**: Make the smallest edit that fixes the issue. Don't refactor unrelated code.
7. **Report clearly**: State what you changed, why, and what the user should see differently.
8. **Consult instructions**: Treat everything under `.github/instructions/` (and `.github/copilot-instructions.md`) as binding rules/notes; read the relevant instruction files before modifying any spec, DSL code, or animation.

## Available DSL Components (partial list)
Title, Subtitle, PatternText, PatternBreakdown, BeatStrip, BeatPlayback,
CycleDivisionBar, HitTimeline, LayerRow, LinearTimeline, CircularReferenceView,
MorphTransition, PlayheadSweep, SideBySideComparison, FrequencySpectrumSweep,
OscilloscopeView, ADSREnvelope, LowPassFilterView, LiveOscilloscope,
ADSRWaveMultiplication, PercussiveVsPadComparison, PianoRoll, NoteNumberLine,
ScaleGrid, WaveformAutomation, CodeBlock, BeatGrid
""".strip()


# ---------------------------------------------------------------------------
# Video context resolution  (kept from original — maps video path → spec file)
# ---------------------------------------------------------------------------
def _resolve_video_context(video_src: str | None) -> dict[str, object]:
    ctx: dict[str, object] = {
        "allowed_files": [],
        "scene_class": None,
        "folder": None,
        "render_command": None,
        "video_rel_path": video_src or "",
    }
    if not video_src:
        return ctx

    normalized = video_src.split("?")[0]
    m = re.search(r"/anim/videos/([^/]+)/([^/]+)/([^/]+)$", normalized)
    folder = scene_class = None
    if m:
        folder, _, filename = m.group(1), m.group(2), m.group(3)
        scene_class = Path(filename).stem
    else:
        m2 = re.search(r"/anim/videos/([^/]+)/", normalized)
        if m2:
            folder = m2.group(1)
        filename = normalized.rsplit("/", 1)[-1]
        scene_class = Path(filename).stem if filename else None

    ctx["folder"] = folder
    ctx["scene_class"] = scene_class

    allowed: list[str] = []
    allowed.extend([
        "anim/video_dsl/components.py",
        "anim/video_dsl/__init__.py",
    ])
    if folder:
        spec = PROJECT_ROOT / "anim" / "specs" / f"{folder}.py"
        legacy = PROJECT_ROOT / "anim" / f"{folder}.py"
        if spec.exists():
            allowed.append(f"anim/specs/{folder}.py")
        if legacy.exists():
            allowed.append(f"anim/{folder}.py")
        allowed.append(f"public/anim/videos/{folder}/")

        if spec.exists() and scene_class:
            ctx["render_command"] = (
                "cd /path/to/music-course/anim && "
                "http_proxy=http://100.64.0.22:12334 https_proxy=http://100.64.0.22:12334 "
                "python -m video_dsl.cli "
                f"specs/{folder}.py --render "
                "--media-dir ../public/anim --use-wrapper -ql --disable-caching"
            )

    if normalized:
        allowed.append(f"public{normalized}")

    # deduplicate
    seen: set[str] = set()
    ctx["allowed_files"] = [p for p in allowed if p not in seen and not seen.add(p)]  # type: ignore[func-returns-value]
    return ctx


def _build_user_prompt(user_prompt: str, video_id: str, video_src: str | None) -> str:
    """Build the per-request user message with video context appended."""
    sanitized = (user_prompt or "").strip() or "Determine what needs to be done for this video."

    lines = [f"- Target video key: {video_id}"]
    if video_src:
        lines.append(f"- Video source path: {video_src}")

    vc = _resolve_video_context(video_src)
    af = vc.get("allowed_files") or []
    if af:
        lines.append("Allowed files (do NOT touch others):")
        for i, p in enumerate(af, 1):
            lines.append(f"  {i}. {p}")
    sc = vc.get("scene_class")
    if sc:
        lines.append(f"Scene class: {sc}")
    rc = vc.get("render_command")
    if rc:
        lines.append(f"Render command:\n  {rc}")

    return f"{sanitized}\n\n---\nVideo context:\n" + "\n".join(lines)


# ---------------------------------------------------------------------------
# SDK client singleton
# ---------------------------------------------------------------------------
_copilot_client: CopilotClient | None = None
_client_lock = asyncio.Lock()


async def get_copilot_client() -> CopilotClient:
    global _copilot_client
    async with _client_lock:
        if _copilot_client is None:
            _copilot_client = CopilotClient({"cli_url": COPILOT_CLI_URL})
            await _copilot_client.start()
            logger.info("CopilotClient connected to %s", COPILOT_CLI_URL)
        return _copilot_client


# ---------------------------------------------------------------------------
# Per-video job tracking  (same polling API as before)
# ---------------------------------------------------------------------------
@dataclass
class VideoJob:
    video_id: str
    user_prompt: str
    engineered_prompt: str
    video_src: str
    model: str | None = None
    created_at: float = field(default_factory=time.time)
    output_parts: list[str] = field(default_factory=list)
    _cache: str = field(default="", repr=False)
    _dirty: bool = field(default=False, repr=False)
    cursor: int = 0
    finished: bool = False
    error: str | None = None
    session_id: str | None = None
    task: asyncio.Task | None = field(default=None, repr=False)
    cancelled: bool = False
    _last_chunk: str = field(default="", repr=False)
    _last_chunk_at: float = field(default=0.0, repr=False)
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)

    async def append(self, text: str) -> None:
        async with self._lock:
            if text and text == self._last_chunk and (time.time() - self._last_chunk_at) < 0.5:
                return
            self.output_parts.append(text)
            self.cursor += len(text)
            self._dirty = True
            self._last_chunk = text
            self._last_chunk_at = time.time()

    async def snapshot(self) -> str:
        async with self._lock:
            if self._dirty:
                self._cache = "".join(self.output_parts)
                self._dirty = False
            return self._cache

    async def read_from(self, cur: int) -> tuple[str, int]:
        snap = await self.snapshot()
        cur = max(0, min(cur, len(snap)))
        return snap[cur:], len(snap)

    async def cancel(self) -> None:
        self.cancelled = True
        if self.task and not self.task.done():
            self.task.cancel()


class JobManager:
    def __init__(self) -> None:
        self._jobs: dict[str, VideoJob] = {}
        self._lock = asyncio.Lock()

    async def start_job(self, *, video_id: str, user_prompt: str,
                        engineered_prompt: str, video_src: str,
                        model: str | None = None) -> VideoJob:
        async with self._lock:
            old = self._jobs.get(video_id)
            if old:
                await old.cancel()
        async with _session_lock:
            has_session = video_id in _video_sessions
        if not has_session:
            restored = await _load_persisted_session_id(video_id)
            if restored:
                async with _session_lock:
                    _video_sessions.setdefault(video_id, restored)
        job = VideoJob(
            video_id=video_id,
            user_prompt=user_prompt,
            engineered_prompt=engineered_prompt,
            video_src=video_src,
            model=model,
        )
        async with _session_lock:
            job.session_id = _video_sessions.get(video_id)
        self._jobs[video_id] = job
        job.task = asyncio.create_task(_run_sdk_job(job))
        return job

    async def get_job(self, video_id: str) -> VideoJob:
        async with self._lock:
            job = self._jobs.get(video_id)
        if job:
            return job
        # try loading from disk
        persisted = await _load_persisted(video_id)
        if persisted:
            async with self._lock:
                self._jobs[video_id] = persisted
            return persisted
        raise KeyError(f"No job found for video '{video_id}'")

    async def reset(self, video_id: str) -> None:
        async with self._lock:
            job = self._jobs.pop(video_id, None)
        if job:
            await job.cancel()


job_manager = JobManager()


# ---------------------------------------------------------------------------
# SDK-based job runner
# ---------------------------------------------------------------------------
# Per-video SDK session IDs for conversation continuity
_video_sessions: dict[str, str] = {}
_session_lock = asyncio.Lock()


async def _run_sdk_job(job: VideoJob) -> None:
    """Execute a prompt via the Copilot SDK and stream events into the job."""
    try:
        client = await get_copilot_client()
        model = job.model or COPILOT_MODEL

        # Check if we have a previous session for this video (resume)
        async with _session_lock:
            prev_session_id = _video_sessions.get(job.video_id)

        if prev_session_id:
            try:
                session = await client.resume_session(prev_session_id, {
                    "model": model,
                    "working_directory": HOST_PROJECT_ROOT,
                    "streaming": True,
                    "system_message": {"mode": "append", "content": SYSTEM_PROMPT},
                })
                job.session_id = prev_session_id
                await job.append(f"📎 Resuming session {prev_session_id[:8]}…\n\n")
            except Exception as exc:
                logger.warning("Failed to resume session %s: %s", prev_session_id, exc)
                prev_session_id = None

        if not prev_session_id:
            session = await client.create_session({
                "model": model,
                "working_directory": HOST_PROJECT_ROOT,
                "streaming": True,
                "system_message": {"mode": "append", "content": SYSTEM_PROMPT},
            })
            job.session_id = session.session_id
            async with _session_lock:
                _video_sessions[job.video_id] = session.session_id
            await job.append(f"🆕 Session {session.session_id[:8]}…\n\n")

        # Subscribe to streaming events
        done = asyncio.Event()

        def _normalize_tool_payload(payload):
            if payload is None:
                return None
            if isinstance(payload, str):
                return payload
            if hasattr(payload, "model_dump"):
                return payload.model_dump()
            if hasattr(payload, "dict"):
                return payload.dict()
            if hasattr(payload, "__dict__"):
                return payload.__dict__
            return payload

        def _truncate(text: str, max_len: int) -> str:
            return text[:max_len] + ("…" if len(text) > max_len else "")

        def _extract_result_text(payload) -> str:
            if isinstance(payload, dict):
                result = _normalize_tool_payload(payload.get("result"))
                if isinstance(result, dict):
                    result = result.get("content") or result.get("detailed_content") or result
                if isinstance(result, str):
                    return result.strip()
            return ""

        def _summarize_tool_payload(payload, *, max_len: int = 180) -> tuple[str, dict]:
            payload = _normalize_tool_payload(payload)
            details: dict = {}
            if payload is None:
                return "", details
            if isinstance(payload, str):
                text = payload.strip()
                if text:
                    details["content"] = _truncate(text, max_len)
                return _truncate(text, max_len), details
            if isinstance(payload, dict):
                allowlist = {
                    "command",
                    "args",
                    "arguments",
                    "path",
                    "cwd",
                    "exit_code",
                    "status",
                    "message",
                    "detail",
                    "error",
                    "stdout",
                    "stderr",
                    "content",
                    "detailed_content",
                    "intent",
                    "result",
                }
                details = {
                    key: value
                    for key, value in payload.items()
                    if key in allowlist and value not in (None, "", [], {})
                }
                result_text = _extract_result_text(payload)
                if result_text and "content" not in details and "detailed_content" not in details:
                    details["content"] = _truncate(result_text, max_len)
                summary_parts = []
                if details.get("command"):
                    summary_parts.append(str(details.get("command")))
                if details.get("path"):
                    summary_parts.append(str(details.get("path")))
                if details.get("status"):
                    summary_parts.append(f"status={details.get('status')}")
                if details.get("exit_code") is not None:
                    summary_parts.append(f"exit_code={details.get('exit_code')}")
                if not summary_parts and result_text:
                    summary_parts.append(_truncate(result_text, max_len))
                summary = " · ".join(summary_parts)
                return _truncate(summary, max_len), details
            text = str(payload).strip()
            if text:
                details["content"] = _truncate(text, max_len)
            return _truncate(text, max_len), details

        def _tool_event_block(tool: str, phase: str, summary: str, details: dict) -> str:
            payload = {
                "tool": tool,
                "phase": phase,
                "summary": summary,
                "details": details,
            }
            return f"\n[[TOOLCALL]]{json.dumps(payload, ensure_ascii=False)}[[/TOOLCALL]]\n"

        def on_event(event):
            etype = event.type
            data = event.data
            text = ""

            if etype == SessionEventType.ASSISTANT_MESSAGE_DELTA:
                text = getattr(data, "delta_content", "") or ""
            elif etype == SessionEventType.ASSISTANT_MESSAGE:
                text = ""  # final message — delta already sent content
            elif etype == SessionEventType.ASSISTANT_INTENT:
                intent = getattr(data, "intent", "") or getattr(data, "content", "") or ""
                if intent:
                    text = f"\n🎯 *{intent}*\n"
            elif etype == SessionEventType.TOOL_EXECUTION_START:
                tool = (
                    getattr(data, "tool_name", "")
                    or getattr(data, "name", "")
                    or getattr(data, "mcp_tool_name", "")
                    or "tool"
                )
                payload = (
                    getattr(data, "input", None)
                    or getattr(data, "arguments", None)
                    or getattr(data, "payload", None)
                    or data
                )
                summary, details = _summarize_tool_payload(payload)
                text = _tool_event_block(tool, "start", summary, details)
            elif etype == SessionEventType.TOOL_EXECUTION_COMPLETE:
                tool = (
                    getattr(data, "tool_name", "")
                    or getattr(data, "name", "")
                    or getattr(data, "mcp_tool_name", "")
                    or "tool"
                )
                payload = (
                    getattr(data, "output", None)
                    or getattr(data, "result", None)
                    or getattr(data, "payload", None)
                    or data
                )
                summary, details = _summarize_tool_payload(payload)
                text = _tool_event_block(tool, "complete", summary, details)
            elif etype == SessionEventType.SESSION_ERROR:
                msg = getattr(data, "message", "") or str(data)
                text = f"\n❌ Error: {msg}\n"
                done.set()
            elif etype == SessionEventType.SESSION_IDLE:
                done.set()

            if text:
                asyncio.get_event_loop().create_task(job.append(text))

        unsubscribe = session.on(on_event)
        try:
            await session.send({"prompt": job.engineered_prompt})
            await asyncio.wait_for(done.wait(), timeout=COPILOT_TIMEOUT)
        except asyncio.TimeoutError:
            job.error = "Session timed out"
            await job.append("\n⏱️ Session timed out.\n")
        except asyncio.CancelledError:
            job.error = "Job cancelled"
            raise
        finally:
            unsubscribe()
            # Don't destroy session — keep it for follow-ups

    except asyncio.CancelledError:
        job.error = job.error or "Job cancelled"
    except Exception as exc:
        logger.exception("SDK job error for video %s", job.video_id)
        job.error = str(exc)
        await job.append(f"\n❌ {exc}\n")
    finally:
        job.finished = True
        await _persist_job(job)


# ---------------------------------------------------------------------------
# Persistence (disk-backed, for page refreshes)
# ---------------------------------------------------------------------------
async def _persist_job(job: VideoJob) -> None:
    try:
        snap = await job.snapshot()
        payload = {
            "video_id": job.video_id,
            "user_prompt": job.user_prompt,
            "engineered_prompt": job.engineered_prompt,
            "output": snap,
            "cursor": job.cursor,
            "finished": job.finished,
            "error": job.error,
            "session_id": job.session_id,
            "updated_at": time.time(),
        }
        path = SESSIONS_DIR / f"{job.video_id}.json"
        await asyncio.to_thread(path.write_text, json.dumps(payload, ensure_ascii=False))
    except Exception:
        logger.exception("Failed to persist job for %s", job.video_id)


async def _load_persisted(video_id: str) -> VideoJob | None:
    candidates = [video_id]
    if "__" in video_id:
        legacy = video_id.split("__", 1)[0]
        if legacy and legacy not in candidates:
            candidates.append(legacy)

    for cid in candidates:
        path = SESSIONS_DIR / f"{cid}.json"
        if not path.exists():
            continue
        try:
            data = json.loads(await asyncio.to_thread(path.read_text))
            job = VideoJob(
                video_id=video_id,
                user_prompt=data.get("user_prompt", ""),
                engineered_prompt=data.get("engineered_prompt", ""),
                video_src="",
            )
            output = data.get("output", "")
            if output:
                job.output_parts = [output]
                job.cursor = len(output)
                job._dirty = True
            job.finished = bool(data.get("finished", False))
            job.error = data.get("error")
            job.session_id = data.get("session_id")
            if job.session_id:
                async with _session_lock:
                    _video_sessions.setdefault(video_id, job.session_id)
            return job
        except Exception:
            logger.exception("Failed to load persisted job for %s", cid)
    return None


async def _load_persisted_session_id(video_id: str) -> str | None:
    candidates = [video_id]
    if "__" in video_id:
        legacy = video_id.split("__", 1)[0]
        if legacy and legacy not in candidates:
            candidates.append(legacy)
    for cid in candidates:
        path = SESSIONS_DIR / f"{cid}.json"
        if not path.exists():
            continue
        try:
            data = json.loads(await asyncio.to_thread(path.read_text))
            session_id = data.get("session_id")
            if session_id:
                return session_id
        except Exception:
            logger.exception("Failed to load persisted session for %s", cid)
    return None


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Music Course Video Agent (SDK)",
    version="2.0.0",
    docs_url="/api/video-agent/docs",
    redoc_url="/api/video-agent/redoc",
    openapi_url="/api/video-agent/openapi.json",
)


class VideoChatPayload(BaseModel):
    prompt: str = Field(..., min_length=1)
    video_src: str = Field(
        ..., min_length=1,
        validation_alias=AliasChoices("video_src", "videoSrc"),
        alias="video_src",
    )
    api_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("api_key", "apiKey"),
        alias="api_key",
    )
    reset_session: bool = Field(
        False, alias="resetSession",
        validation_alias=AliasChoices("resetSession", "reset_session"),
    )
    model: str | None = Field(
        default=None,
        description="Override the LLM model for this session",
    )
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    video_id: str = Field(..., min_length=1)
    video_src: str = Field(..., min_length=1)
    session_id: str | None = None


async def verify_api_key(request: Request, fallback: str | None = None) -> None:
    if not VIDEO_AGENT_API_KEY:
        return
    key = (
        request.headers.get("X-API-Key")
        or request.headers.get("Authorization", "").replace("Bearer ", "")
        or (fallback or "")
    )
    if not key:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "API key required",
                            headers={"WWW-Authenticate": "Bearer"})
    if key != VIDEO_AGENT_API_KEY:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Invalid API key")


def _job_payload(job: VideoJob) -> dict[str, object]:
    return {
        "video_id": job.video_id,
        "prompt": job.user_prompt,
        "engineered_prompt": job.engineered_prompt,
        "cursor": job.cursor,
        "finished": job.finished,
        "error": job.error,
        "session_id": job.session_id,
        "model": job.model or COPILOT_MODEL,
    }


# ---- Health ----
@app.get("/health")
async def health() -> dict[str, object]:
    connected = _copilot_client is not None
    return {
        "status": "ok" if connected else "not_connected",
        "copilot_cli_url": COPILOT_CLI_URL,
        "connected": connected,
    }


# ---- Models list ----
AVAILABLE_MODELS = [
    {"id": "claude-sonnet-4.5", "label": "Claude Sonnet 4.5 (default) · 1x", "tier": "standard"},
    {"id": "claude-haiku-4.5", "label": "Claude Haiku 4.5 · 0.33x", "tier": "fast"},
    {"id": "claude-opus-4.6", "label": "Claude Opus 4.6 · 3x", "tier": "premium"},
    {"id": "claude-opus-4.6-fast-preview", "label": "Claude Opus 4.6 (fast mode) (Preview) · 9x", "tier": "premium"},
    {"id": "claude-opus-4.5", "label": "Claude Opus 4.5 · 3x", "tier": "premium"},
    {"id": "claude-sonnet-4", "label": "Claude Sonnet 4 · 1x", "tier": "standard"},
    {"id": "gemini-3-pro-preview", "label": "Gemini 3 Pro (Preview) · 1x", "tier": "standard"},
    {"id": "gpt-5.3-codex", "label": "GPT-5.3-Codex · 1x", "tier": "standard"},
    {"id": "gpt-5.2-codex", "label": "GPT-5.2-Codex · 1x", "tier": "standard"},
    {"id": "gpt-5.2", "label": "GPT-5.2 · 1x", "tier": "standard"},
    {"id": "gpt-5.1-codex-max", "label": "GPT-5.1-Codex-Max · 1x", "tier": "standard"},
    {"id": "gpt-5.1-codex", "label": "GPT-5.1-Codex · 1x", "tier": "standard"},
    {"id": "gpt-5.1", "label": "GPT-5.1 · 1x", "tier": "standard"},
    {"id": "gpt-5", "label": "GPT-5 · 1x", "tier": "standard"},
    {"id": "gpt-5.1-codex-mini-preview", "label": "GPT-5.1-Codex-Mini (Preview) · 0.33x", "tier": "fast"},
    {"id": "gpt-5-mini", "label": "GPT-5 mini · 0x", "tier": "fast"},
    {"id": "gpt-4.1", "label": "GPT-4.1 · 0x", "tier": "fast"},
]


@app.get("/api/video-agent/models")
async def list_models(request: Request) -> dict[str, object]:
    await verify_api_key(request)
    return {
        "models": AVAILABLE_MODELS,
        "default": COPILOT_MODEL,
    }


# ---- POST: start job ----
@app.post("/api/video-agent/{video_id}")
async def video_agent_start(request: Request, video_id: str, body: VideoChatPayload) -> JSONResponse:
    await verify_api_key(request, body.api_key)
    vid = unquote(video_id)

    if body.reset_session:
        await job_manager.reset(vid)
        async with _session_lock:
            _video_sessions.pop(vid, None)

    user_prompt = body.prompt.strip()
    engineered = _build_user_prompt(user_prompt, vid, body.video_src)

    job = await job_manager.start_job(
        video_id=vid,
        user_prompt=user_prompt,
        engineered_prompt=engineered,
        video_src=body.video_src,
        model=body.model,
    )
    payload = _job_payload(job)
    payload["message"] = f"Job started. Poll GET /api/video-agent/{vid} for updates."
    return JSONResponse(payload)


# ---- GET: poll job ----
@app.get("/api/video-agent/{video_id}")
async def video_agent_poll(request: Request, video_id: str,
                           cursor: int = Query(default=0)) -> JSONResponse:
    await verify_api_key(request)
    vid = unquote(video_id)
    try:
        job = await job_manager.get_job(vid)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc

    output, next_cursor = await job.read_from(cursor)
    payload = _job_payload(job)
    payload.update({"output": output, "cursor": next_cursor})
    return JSONResponse(payload)


# ---- DELETE: reset session ----
@app.delete("/api/video-agent/{video_id}")
async def video_agent_reset(request: Request, video_id: str) -> JSONResponse:
    await verify_api_key(request)
    vid = unquote(video_id)
    await job_manager.reset(vid)
    async with _session_lock:
        _video_sessions.pop(vid, None)
    return JSONResponse({"status": "reset", "video_id": vid})


# ---- Legacy endpoints ----
@app.post("/chat")
async def chat_legacy(request: Request, payload: dict) -> JSONResponse:
    fallback_key = payload.get("api_key") or payload.get("apiKey") or ""
    await verify_api_key(request, fallback_key)
    try:
        cr = ChatRequest(**payload)
    except ValidationError as exc:
        raise HTTPException(400, json.loads(exc.json())) from exc

    user_prompt = cr.prompt.strip()
    engineered = _build_user_prompt(user_prompt, cr.video_id, cr.video_src)
    job = await job_manager.start_job(
        video_id=cr.video_id, user_prompt=user_prompt,
        engineered_prompt=engineered, video_src=cr.video_src,
    )
    p = _job_payload(job)
    p["message"] = f"Job started. Poll /api/video-agent/{job.video_id} for updates."
    return JSONResponse(p)


@app.delete("/chat/{video_id}")
async def chat_reset_legacy(request: Request, video_id: str) -> JSONResponse:
    await verify_api_key(request)
    await job_manager.reset(video_id)
    async with _session_lock:
        _video_sessions.pop(video_id, None)
    return JSONResponse({"status": "reset", "video_id": video_id})


# ---- Startup / shutdown ----
@app.on_event("startup")
async def on_startup():
    try:
        await get_copilot_client()
    except Exception:
        logger.warning("Could not connect to Copilot CLI at %s on startup", COPILOT_CLI_URL)


@app.on_event("shutdown")
async def on_shutdown():
    global _copilot_client
    if _copilot_client:
        try:
            await _copilot_client.stop()
        except Exception:
            logger.exception("Error stopping CopilotClient")
        _copilot_client = None


if __name__ == "__main__":
    import uvicorn
    logger.info("Copilot CLI URL: %s", COPILOT_CLI_URL)
    logger.info("Model: %s", COPILOT_MODEL)
    uvicorn.run(
        "copilot_video_agent_server:app",
        host="0.0.0.0",
        port=int(os.getenv("COPILOT_AGENT_PORT", "9915")),
        log_level="info",
        reload=VIDEO_AGENT_AUTORELOAD,
        reload_dirs=[str(PROJECT_ROOT)] if VIDEO_AGENT_AUTORELOAD else None,
    )
