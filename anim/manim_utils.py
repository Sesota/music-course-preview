"""
Shared utilities for Manim animations.
Provides reusable components and helper functions to reduce code duplication.
"""

import contextlib
import hashlib
import os
import subprocess
import tempfile
import wave
from pathlib import Path
from types import SimpleNamespace

from manim import (
    BLUE,
    Circle,
    DEGREES,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    GRAY,
    GREEN,
    LEFT,
    Line,
    ORANGE,
    ORIGIN,
    PI,
    PURPLE,
    RED,
    RIGHT,
    Text,
    UP,
    VGroup,
    WHITE,
    Write,
    YELLOW,
    np,
)
import numpy as np


# Color constants for consistent theming
class Colors:
    """Consistent color scheme across all animations"""

    CYCLE = BLUE
    BEAT = YELLOW
    EVENT = RED
    LAYER = GREEN
    EFFECT = PURPLE
    HIGHLIGHT = ORANGE
    SUCCESS = GREEN
    WARNING = ORANGE
    ERROR = RED
    NEUTRAL = GRAY


class AnimationHelpers:
    """Helper methods for common animation patterns"""

    @staticmethod
    def create_title_sequence(
        scene, title_text, subtitle_text=None, duration=2
    ):
        """Create a standard title card with optional subtitle"""
        title = Text(title_text, font_size=48, color=Colors.CYCLE)

        if subtitle_text:
            subtitle = Text(subtitle_text, font_size=28, color=Colors.NEUTRAL)
            subtitle.next_to(title, DOWN, buff=0.3)
            scene.play(Write(title), FadeIn(subtitle))
            scene.wait(duration)
            scene.play(FadeOut(title), FadeOut(subtitle))
            return title, subtitle
        else:
            scene.play(Write(title))
            scene.wait(duration)
            return title

    @staticmethod
    def create_code_display(code_text, font_size=32, color=Colors.HIGHLIGHT):
        """Create a styled code display"""
        return Text(
            code_text, font="Monospace", font_size=font_size, color=color
        )

    @staticmethod
    def create_explanation_text(
        text, font_size=28, color=Colors.SUCCESS, position=DOWN
    ):
        """Create styled explanation text"""
        explanation = Text(text, font_size=font_size, color=color)
        if position:
            explanation.to_edge(position, buff=0.5)
        return explanation


class TimelineHelpers:
    """Helper methods for creating timeline visualizations"""

    @staticmethod
    def create_timeline(length=10, num_beats=4, color=WHITE, stroke_width=3):
        """Create a horizontal timeline with beat markers"""
        timeline = Line(
            LEFT * length / 2,
            RIGHT * length / 2,
            color=color,
            stroke_width=stroke_width,
        )

        markers = VGroup()
        for i in range(num_beats + 1):
            x = -length / 2 + (length / num_beats) * i
            marker = Line(
                UP * 0.2, DOWN * 0.2, color=color, stroke_width=stroke_width
            )
            marker.move_to(timeline.get_start() + RIGHT * (x + length / 2))
            markers.add(marker)

        return timeline, markers

    @staticmethod
    def create_event_dots(
        timeline, num_events, color=Colors.EVENT, radius=0.12
    ):
        """Create evenly spaced event dots along a timeline"""
        dots = VGroup()
        timeline_length = timeline.get_length()

        for i in range(num_events):
            x_offset = (timeline_length / num_events) * (
                i + 0.5
            ) - timeline_length / 2
            pos = timeline.get_center() + RIGHT * x_offset
            dot = Dot(pos, radius=radius, color=color)
            dots.add(dot)

        return dots

    @staticmethod
    def create_playhead(height=2, color=Colors.HIGHLIGHT, stroke_width=6):
        """Create a playhead indicator for timeline animations"""
        playhead = Line(
            UP * height / 2,
            DOWN * height / 2,
            color=color,
            stroke_width=stroke_width,
        )
        return playhead


class ClockHelpers:
    """Helper methods for creating clock-based visualizations"""

    @staticmethod
    def create_clock(radius=2, color=WHITE, stroke_width=4):
        """Create a basic clock circle with center dot"""
        clock = Circle(radius=radius, color=color, stroke_width=stroke_width)
        center_dot = Dot(ORIGIN, color=color)
        return clock, center_dot

    @staticmethod
    def create_clock_markers(
        radius=2,
        num_major=4,
        num_minor=0,
        major_color=YELLOW,
        minor_color=GRAY,
    ):
        """Create clock face markers (major and optional minor divisions)"""
        major_markers = VGroup()

        # Major markers (e.g., 12, 3, 6, 9)
        for i in range(num_major):
            angle = i * (360 / num_major) * DEGREES
            start = radius * np.array(
                [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
            )
            end = (radius - 0.2) * np.array(
                [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
            )
            marker = Line(start, end, color=major_color, stroke_width=6)
            major_markers.add(marker)

        # Optional minor markers
        minor_markers = VGroup()
        if num_minor > 0:
            for i in range(num_minor):
                if (
                    i % (num_minor // num_major) != 0
                ):  # Skip major marker positions
                    angle = i * (360 / num_minor) * DEGREES
                    start = radius * np.array(
                        [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
                    )
                    end = (radius - 0.1) * np.array(
                        [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
                    )
                    marker = Line(
                        start, end, color=minor_color, stroke_width=3
                    )
                    minor_markers.add(marker)

        return major_markers, minor_markers

    @staticmethod
    def create_clock_hand(length=2.3, color=Colors.HIGHLIGHT, stroke_width=6):
        """Create a clock hand pointing upward"""
        hand = Line(
            ORIGIN, UP * length, color=color, stroke_width=stroke_width
        )
        hand.add_tip(tip_length=0.2)
        return hand

    @staticmethod
    def create_clock_labels(radius=2.7, num_labels=4, font_size=32):
        """Create numbered labels around a clock face"""
        labels = VGroup()
        for i in range(num_labels):
            angle = i * (360 / num_labels) * DEGREES
            pos = radius * np.array(
                [np.cos(angle - PI / 2), np.sin(angle - PI / 2), 0]
            )
            label = Text(str(i + 1), font_size=font_size, color=WHITE)
            label.move_to(pos)
            labels.add(label)
        return labels


class PatternHelpers:
    """Helper methods for visualizing sound patterns"""

    @staticmethod
    def create_pattern_dots(
        pattern_string,
        spacing=0.5,
        color=Colors.EVENT,
        rest_color=Colors.NEUTRAL,
    ):
        """
        Create visual representation of a pattern like "bd*4" or "~ sn ~ sn"
        Returns VGroup of dots or rest symbols
        """
        symbols = VGroup()

        # Simple parsing - this is a placeholder for more complex mini-notation parsing
        if "*" in pattern_string:
            # Handle multiplication pattern like "bd*4"
            num = int(pattern_string.split("*")[1])
            for i in range(num):
                dot = Dot(radius=0.1, color=color)
                dot.shift(RIGHT * i * spacing)
                symbols.add(dot)
        else:
            # Handle space-separated pattern like "~ sn ~ sn"
            parts = pattern_string.strip('"').split()
            for i, part in enumerate(parts):
                if part == "~":
                    rest = Text("·", font_size=24, color=rest_color)
                else:
                    rest = Dot(radius=0.1, color=color)
                rest.shift(RIGHT * i * spacing)
                symbols.add(rest)

        return symbols


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_AUDIO_DIR = PROJECT_ROOT / "public" / "anim" / "audio"
PATTERN_AUDIO_CACHE = PUBLIC_AUDIO_DIR / "cache"


class VoiceoverHelpers:
    """Helper methods for voiceover integration"""

    @staticmethod
    def setup_voiceover_service(scene):
        """Setup gTTS voiceover service for a scene"""
        from manim_voiceover.services.gtts import GTTSService

        scene.set_speech_service(GTTSService(lang="en", tld="com"))

    @staticmethod
    def create_voiceover_title(
        scene, title_text, voiceover_text, position=UP, buff=0.4
    ):
        """Create title with synchronized voiceover"""
        title = Text(title_text, font_size=42, color=Colors.CYCLE)

        with scene.voiceover(text=voiceover_text) as tracker:
            scene.play(Write(title))
            scene.wait(1)
            scene.play(title.animate.to_edge(position, buff=buff))

        return title

    @staticmethod
    def play_pattern_audio(
        scene,
        audio_path,
        gain=0.65,
        start_after=0.0,
    ):
        """Schedule pattern audio playback relative to the current scene time."""

        path = Path(audio_path)
        if not path.is_file():
            raise FileNotFoundError(f"Pattern audio not found: {audio_path}")

        if start_after < 0:
            raise ValueError("start_after must be >= 0")

        scene.add_sound(str(path), time_offset=start_after, gain=gain)

    @staticmethod
    def pattern_voiceover(
        scene,
        pattern,
        cps=0.9,
        *,
        audio_path=None,
        cycles=8,
        tail=0.5,
        gain=0.65,
        sample_pack=None,
        start_after=0.0,
        max_duration=None,
    ):
        """Context manager that plays a Strudel pattern (no narration) during an animation block.

        The optional max_duration clamp prevents runaway waits if an exported pattern
        ends up much longer than the accompanying animation."""

        path = VoiceoverHelpers._resolve_pattern_audio(
            pattern,
            cps,
            cycles,
            tail,
            sample_pack,
            audio_path,
        )
        duration = VoiceoverHelpers._get_audio_duration(path)
        if max_duration is not None:
            duration = min(duration, max_duration)
        return _PatternVoiceoverContext(scene, path, duration, gain, start_after)

    @staticmethod
    def resolve_pattern_audio(
        pattern,
        *,
        cps=0.9,
        cycles=4,
        tail=0.5,
        sample_pack=None,
    ):
        """Return (and cache) a rendered audio path for a mini-notation pattern."""

        path = VoiceoverHelpers._resolve_pattern_audio(
            pattern,
            cps,
            cycles,
            tail,
            sample_pack,
            None,
        )
        if not VoiceoverHelpers._is_valid_audio_file(path):
            try:
                Path(path).unlink(missing_ok=True)  # type: ignore[attr-defined]
            except Exception:
                pass
            path = VoiceoverHelpers._resolve_pattern_audio(
                pattern,
                cps,
                cycles,
                tail,
                sample_pack,
                None,
            )
        return path

    @staticmethod
    def pattern_audio_asset(
        scene,
        audio_path,
        *,
        gain=0.65,
        start_after=0.0,
        max_duration=None,
        stop_after=None,
        fade_out=0.2,
        debug_pattern: str | None = None,
        register_debug: bool = True,
    ):
        """Context manager for playing a pre-rendered audio asset with optional truncation/fade."""

        path = Path(audio_path)
        if not path.is_file():
            raise FileNotFoundError(f"Pattern audio not found: {path}")

        duration = VoiceoverHelpers._get_audio_duration(path)
        temp_clip = None

        if stop_after is not None and stop_after > 0 and stop_after < duration:
            temp_clip = VoiceoverHelpers._render_audio_clip(path, stop_after, fade_out)
            path = temp_clip
            duration = stop_after

        if max_duration is not None:
            duration = min(duration, max_duration)

        return _PatternVoiceoverContext(
            scene,
            path,
            duration,
            gain,
            start_after,
            temp_clip_path=temp_clip,
            debug_pattern=debug_pattern,
            register_debug=register_debug,
        )

    @staticmethod
    def _resolve_pattern_audio(pattern, cps, cycles, tail, sample_pack, audio_path):
        if audio_path is not None:
            return Path(audio_path)

        PATTERN_AUDIO_CACHE.mkdir(parents=True, exist_ok=True)
        fingerprint = f"{pattern}|{cps}|{cycles}|{tail}|{sample_pack or ''}"
        slug = hashlib.md5(fingerprint.encode()).hexdigest()[:12]
        target = PATTERN_AUDIO_CACHE / f"pattern_{slug}.wav"
        if target.exists():
            return target

        script_path = PROJECT_ROOT / "scripts" / "export_strudel_audio.mjs"
        cmd = [
            "node",
            str(script_path),
            "--pattern",
            pattern,
            "--cps",
            str(cps),
            "--cycles",
            str(cycles),
            "--tail",
            str(tail),
            "--out",
            str(target),
        ]
        if sample_pack:
            cmd.extend(["--samplePack", sample_pack])

        subprocess.run(cmd, check=True, cwd=PROJECT_ROOT)
        return target

    @staticmethod
    def _get_audio_duration(path):
        """Get audio duration using ffprobe (more reliable than wave module for some WAV files)."""
        path = Path(path)
        try:
            # Use ffprobe for reliable duration - handles corrupt WAV headers
            import subprocess
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
        except (subprocess.SubprocessError, ValueError, FileNotFoundError):
            pass
        # Fallback to wave module
        if path.suffix.lower() == ".wav":
            try:
                with contextlib.closing(wave.open(str(path), "rb")) as wf:
                    frames = wf.getnframes()
                    rate = wf.getframerate()
                    if rate > 0:
                        return frames / float(rate)
            except (wave.Error, EOFError, OSError):
                pass
        return 8.0

    @staticmethod
    def _render_audio_clip(path, stop_after, fade_out):
        path = Path(path)
        with wave.open(str(path), "rb") as wf:
            params = wf.getparams()
            frame_rate = wf.getframerate()
            sample_width = wf.getsampwidth()
            channels = wf.getnchannels()

            total_frames = int(stop_after * frame_rate)
            wf.rewind()
            frames = wf.readframes(total_frames)

        dtype_map = {1: np.int8, 2: np.int16, 4: np.int32}
        dtype = dtype_map.get(sample_width)
        if dtype is None:
            raise ValueError(f"Unsupported sample width: {sample_width}")

        audio = np.frombuffer(frames, dtype=dtype).copy()
        if channels > 1:
            audio = audio.reshape(-1, channels)
        else:
            audio = audio.reshape(-1, 1)

        fade_samples = int(max(0.0, min(fade_out, stop_after)) * frame_rate)
        if fade_samples > 0 and fade_samples < len(audio):
            fade_curve = np.linspace(1.0, 0.0, fade_samples, endpoint=True)
            audio[-fade_samples:] = (audio[-fade_samples:] * fade_curve[:, None]).astype(audio.dtype)

        if channels == 1:
            audio_out = audio.flatten()
        else:
            audio_out = audio.reshape(-1)

        temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        temp_file.close()
        with wave.open(temp_file.name, "wb") as wf_out:
            wf_out.setnchannels(channels)
            wf_out.setsampwidth(sample_width)
            wf_out.setframerate(frame_rate)
            wf_out.writeframes(audio_out.tobytes())

        return Path(temp_file.name)

    @staticmethod
    def _is_valid_audio_file(path) -> bool:
        path = Path(path)
        if not path.is_file() or path.stat().st_size < 64:
            return False
        try:
            with contextlib.closing(wave.open(str(path), "rb")) as wf:
                wf.getnframes()
                wf.getframerate()
            return True
        except (wave.Error, EOFError, OSError):
            return False


class _PatternVoiceoverContext:
    def __init__(
        self,
        scene,
        audio_path,
        duration,
        gain,
        start_after,
        temp_clip_path=None,
        debug_pattern: str | None = None,
        register_debug: bool = True,
    ):
        self.scene = scene
        self.audio_path = Path(audio_path)
        self.duration = duration
        self.gain = gain
        self.start_after = start_after
        self._temp_clip_path = temp_clip_path
        self._debug_pattern = debug_pattern
        self._audio_label = self.audio_path.name
        self._register_debug = register_debug

    def __enter__(self):
        register_window = getattr(self.scene, "register_audio_debug_window", None)
        if self._register_debug and callable(register_window):
            register_window(
                start_after=self.start_after,
                duration=self.duration,
                audio_file=self._audio_label,
                pattern_text=self._debug_pattern,
            )
        self.scene.add_sound(
            str(self.audio_path), time_offset=self.start_after, gain=self.gain
        )
        return SimpleNamespace(duration=self.duration)

    def __exit__(self, exc_type, exc, tb):
        if self._temp_clip_path and self._temp_clip_path.exists():
            try:
                os.remove(self._temp_clip_path)
            except OSError:
                pass
        return False
